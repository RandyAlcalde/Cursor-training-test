"""Build minimal official-layout charter workbooks for parser tests."""

from __future__ import annotations

import io
from datetime import date, datetime

from openpyxl import Workbook
from openpyxl.worksheet.worksheet import Worksheet

from charter_poc.manifests.source_charter_v1 import SOURCE_CHARTER_MANIFEST_V1


def new_official_charter_workbook() -> tuple[Workbook, Worksheet]:
    wb = Workbook()
    ws = wb.active
    ws.title = "Sheet1"
    return wb, ws


def apply_official_merges(ws: Worksheet) -> None:
    """Apply merged regions required by SOURCE_CHARTER_MANIFEST_V1 multi-cell mappings."""
    for m in SOURCE_CHARTER_MANIFEST_V1.mappings:
        if ":" in m.range_a1:
            ws.merge_cells(m.range_a1)


def save_workbook_bytes(wb: Workbook) -> bytes:
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def build_charter_with_values(
    *,
    project_name: str | None = "Phoenix Rollout",
    project_start: date | datetime | str | float | None = date(2026, 1, 15),
    project_end: date | datetime | str | None = date(2026, 12, 31),
    out_of_support: date | datetime | str | None = date(2030, 6, 1),
    portfolio: str | None = "Digital",
    submitted_by: str | None = "jdoe",
    solution_owner: str | None = "TBD",
    eit_vp: str | None = "TBD",
    health: str | None = "Green",
    category: str | None = "Infrastructure",
    project_description: str | None = "Long description line one.\nLine two.",
    risk_of_not_doing: str | None = "Operational risk if deferred.",
    npv: str | None = "1.2M",
) -> bytes:
    wb, ws = new_official_charter_workbook()
    apply_official_merges(ws)
    if project_name is not None:
        ws["B3"] = project_name
    if project_start is not None:
        ws["B12"] = project_start
    if project_end is not None:
        ws["D12"] = project_end
    if out_of_support is not None:
        ws["B13"] = out_of_support
    if portfolio is not None:
        ws["B11"] = portfolio
    if submitted_by is not None:
        ws["D11"] = submitted_by
    if solution_owner is not None:
        ws["F11"] = solution_owner
    if eit_vp is not None:
        ws["H11"] = eit_vp
    if health is not None:
        ws["F12"] = health
    if category is not None:
        ws["H12"] = category
    if project_description is not None:
        ws["B16"] = project_description
    if risk_of_not_doing is not None:
        ws["B18"] = risk_of_not_doing
    if npv is not None:
        ws["G5"] = npv
    return save_workbook_bytes(wb)
