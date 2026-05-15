from __future__ import annotations

import io
import zipfile
from datetime import date, datetime
from pathlib import Path
from typing import BinaryIO

from openpyxl import load_workbook
from openpyxl.utils import range_boundaries
from openpyxl.utils.datetime import CALENDAR_MAC_1904, CALENDAR_WINDOWS_1900, from_excel
from openpyxl.worksheet.cell_range import CellRange
from openpyxl.worksheet.worksheet import Worksheet

from charter_poc.manifests.source_charter_v1 import SOURCE_CHARTER_MANIFEST_V1, SourceCharterManifestV1
from charter_poc.schema.parse_result import (
    CharterParseResult,
    CharterStructureError,
    ExcelValueKind,
    FactProvenance,
)
from charter_poc.schema.project import SourceFacts

DATE_FIELD_IDS: frozenset[str] = frozenset(
    {"project_start_date", "project_end_date", "out_of_support_date"}
)


def _is_multi_cell_range(range_a1: str) -> bool:
    min_col, min_row, max_col, max_row = range_boundaries(range_a1)
    return (min_col, min_row) != (max_col, max_row)


def _assert_official_xlsx_package_is_safe(raw: bytes) -> None:
    """Reject macros/VBA parts and external link parts without executing workbook formulas."""
    with zipfile.ZipFile(io.BytesIO(raw), "r") as zf:
        for name in zf.namelist():
            lower = name.replace("\\", "/").lower()
            if lower == "xl/vbaproject.bin" or lower.endswith("/vbaproject.bin"):
                raise CharterStructureError(
                    "Workbook contains VBA/macros (xl/vbaProject.bin); not supported for charter ingest."
                )
            if lower.startswith("xl/externallinks/"):
                raise CharterStructureError(
                    "Workbook contains external link parts (xl/externalLinks/); not supported for charter ingest."
                )


def _merge_bounds_match_manifest(ws: Worksheet, range_a1: str) -> bool:
    expected_bounds = CellRange(range_a1).bounds
    for merged in ws.merged_cells.ranges:
        if merged.bounds == expected_bounds:
            return True
    return False


def _validate_merge_layout(ws: Worksheet, mapping_range_a1: str, field_id: str, sheet: str) -> None:
    if not _is_multi_cell_range(mapping_range_a1):
        return
    if not _merge_bounds_match_manifest(ws, mapping_range_a1):
        raise CharterStructureError(
            f"Charter layout invalid for field {field_id!r} on sheet {sheet!r}: "
            f"expected merged region {mapping_range_a1!r} (official template structure)."
        )


def _cell_raw_display(value: object) -> tuple[str | None, ExcelValueKind]:
    if value is None:
        return None, "empty"
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE", "bool"
    if isinstance(value, int):
        return str(value), "number"
    if isinstance(value, float):
        if value.is_integer():
            return str(int(value)), "number"
        return repr(value), "number"
    if isinstance(value, datetime):
        return value.date().isoformat(), "date"
    if isinstance(value, date):
        return value.isoformat(), "date"
    if isinstance(value, str):
        return value, "string"
    return str(value), "other"


def _coerce_charter_date(
    value: object,
    *,
    epoch,
    warnings: list[str],
    field_id: str,
) -> date | None:
    if value is None:
        return None
    if isinstance(value, bool):
        warnings.append(f"{field_id}: boolean cell is not a valid date.")
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, (int, float)):
        try:
            return from_excel(float(value), epoch=epoch).date()
        except Exception:
            raw, _ = _cell_raw_display(value)
            warnings.append(
                f"{field_id}: numeric cell could not be interpreted as an Excel date ({raw!r})."
            )
            return None
    if isinstance(value, str):
        s = value.strip()
        if not s:
            return None
        try:
            return date.fromisoformat(s)
        except ValueError:
            pass
        for fmt in ("%m/%d/%Y", "%m/%d/%y", "%Y/%m/%d", "%d-%b-%Y", "%d-%b-%y"):
            try:
                return datetime.strptime(s, fmt).date()
            except ValueError:
                continue
        warnings.append(f"{field_id}: could not parse date from cell value ({s!r}).")
        return None
    raw, kind = _cell_raw_display(value)
    warnings.append(f"{field_id}: unsupported cell type for date field ({kind}, {raw!r}).")
    return None


def _string_fact_value(value: object) -> tuple[str | None, str | None, ExcelValueKind]:
    raw, kind = _cell_raw_display(value)
    if kind == "empty" or raw is None:
        return None, raw, "empty"
    if kind == "string":
        if raw.strip() == "":
            return None, raw, "string"
        return raw, raw, "string"
    text = raw
    if text.strip() == "":
        return None, raw, kind
    return text, raw, kind


def _load_workbook_bytes(data: bytes):
    return load_workbook(
        filename=io.BytesIO(data),
        data_only=True,
        read_only=False,
        keep_vba=False,
    )


def parse_official_charter_workbook(
    workbook: str | Path | bytes | BinaryIO,
    *,
    manifest: SourceCharterManifestV1 = SOURCE_CHARTER_MANIFEST_V1,
) -> CharterParseResult:
    """Read the official charter layout into :class:`SourceFacts` with provenance (deterministic, no AI)."""
    if hasattr(workbook, "read"):
        raw = workbook.read()  # type: ignore[union-attr]
        if not isinstance(raw, (bytes, bytearray)):
            raise TypeError("BinaryIO must return bytes")
        raw = bytes(raw)
    elif isinstance(workbook, (bytes, bytearray)):
        raw = bytes(workbook)
    else:
        raw = Path(workbook).read_bytes()

    if raw[:2] != b"PK":
        raise CharterStructureError("Not a ZIP-based .xlsx package (expected PK header).")

    _assert_official_xlsx_package_is_safe(raw)

    wb = None
    try:
        wb = _load_workbook_bytes(raw)
        required_sheets = {m.sheet for m in manifest.mappings}
        missing_names = sorted(required_sheets - set(wb.sheetnames))
        if missing_names:
            raise CharterStructureError(
                f"Missing required worksheet(s) {missing_names!r}; "
                f"found {sorted(wb.sheetnames)!r}."
            )

        facts: dict[str, object] = {}
        provenance: dict[str, FactProvenance] = {}
        warnings: list[str] = []
        missing: list[str] = []

        epoch = CALENDAR_MAC_1904 if wb.date1904 else CALENDAR_WINDOWS_1900

        for mapping in manifest.mappings:
            ws = wb[mapping.sheet]
            _validate_merge_layout(ws, mapping.range_a1, mapping.field_id, mapping.sheet)

            value = ws[mapping.anchor_a1].value
            raw_disp, vk = _cell_raw_display(value)

            if mapping.field_id in DATE_FIELD_IDS:
                coerced = _coerce_charter_date(
                    value, epoch=epoch, warnings=warnings, field_id=mapping.field_id
                )
                facts[mapping.field_id] = coerced
                provenance[mapping.field_id] = FactProvenance(
                    field_id=mapping.field_id,
                    sheet=mapping.sheet,
                    range_a1=mapping.range_a1,
                    anchor_a1=mapping.anchor_a1,
                    raw_display=raw_disp,
                    excel_value_kind=vk,
                    coerced_date=coerced,
                )
                if coerced is None:
                    missing.append(mapping.field_id)
            else:
                text, rd, vks = _string_fact_value(value)
                facts[mapping.field_id] = text
                provenance[mapping.field_id] = FactProvenance(
                    field_id=mapping.field_id,
                    sheet=mapping.sheet,
                    range_a1=mapping.range_a1,
                    anchor_a1=mapping.anchor_a1,
                    raw_display=rd,
                    excel_value_kind=vks,
                    coerced_date=None,
                )
                if text is None:
                    missing.append(mapping.field_id)

        source = SourceFacts.model_validate(facts)
        return CharterParseResult(
            source_facts=source,
            missing_field_ids=sorted(set(missing)),
            warnings=warnings,
            provenance=provenance,
        )
    finally:
        if wb is not None:
            wb.close()


__all__ = ["CharterStructureError", "parse_official_charter_workbook"]
