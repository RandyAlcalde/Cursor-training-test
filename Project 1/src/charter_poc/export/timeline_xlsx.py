"""Write approved detailed timeline content into the official template (F-09)."""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

from openpyxl import load_workbook
from openpyxl.cell.cell import MergedCell
from openpyxl.utils import range_boundaries

from charter_poc.manifests.timeline_template_v1 import DETAILED_TIMELINE_TEMPLATE_MANIFEST_V1
from charter_poc.schema.project import TimelineTemplateWriteValues
from charter_poc.schema.timeline_content import MAX_USABLE_TIMELINE_ROWS, TimelineContentRow

# B–F within the manifest band: task, duration, start, end, comments / notes.
_TIMELINE_COL_OFFSET_TASK = 0
_TIMELINE_COL_OFFSET_DURATION = 1
_TIMELINE_COL_OFFSET_START = 2
_TIMELINE_COL_OFFSET_END = 3
_TIMELINE_COL_OFFSET_COMMENTS = 4


def _set_cell_value(ws, row: int, column: int, value: object | None) -> None:
    cell = ws.cell(row=row, column=column)
    if isinstance(cell, MergedCell):
        return
    cell.value = value


def export_detailed_timeline_workbook(
    template_path: str | Path,
    output_path: str | Path,
    header: TimelineTemplateWriteValues,
    timeline_rows: Sequence[TimelineContentRow],
) -> None:
    """Load template, preserve merges/styles, write header anchors and B8:F265 data rows.

    Column A (A8:A265) is not modified so template numbering stays intact.
    """
    template_path = Path(template_path)
    output_path = Path(output_path)
    if len(timeline_rows) > MAX_USABLE_TIMELINE_ROWS:
        raise ValueError(f"at most {MAX_USABLE_TIMELINE_ROWS} timeline rows may be exported")

    manifest = DETAILED_TIMELINE_TEMPLATE_MANIFEST_V1
    wb = load_workbook(template_path)
    try:
        mappings = {m.field_id: m for m in manifest.write_mappings}
        band = mappings["timeline_rows"]

        for m in manifest.write_mappings:
            if m.field_id == "timeline_rows":
                continue
            ws = wb[m.sheet]
            val = getattr(header, m.field_id)
            cell = ws[m.anchor_a1]
            if isinstance(cell, MergedCell):
                raise RuntimeError(
                    f"timeline header anchor {m.anchor_a1!r} is not the merge top-left cell"
                )
            cell.value = val

        ws_data = wb[band.sheet]
        min_col, min_row, max_col, max_row = range_boundaries(band.range_a1)
        band_row_count = max_row - min_row + 1

        for i in range(band_row_count):
            excel_row = min_row + i
            if i < len(timeline_rows):
                t = timeline_rows[i]
                _set_cell_value(ws_data, excel_row, min_col + _TIMELINE_COL_OFFSET_TASK, t.task_description)
                _set_cell_value(
                    ws_data, excel_row, min_col + _TIMELINE_COL_OFFSET_DURATION, t.duration_display
                )
                _set_cell_value(ws_data, excel_row, min_col + _TIMELINE_COL_OFFSET_START, t.start_date)
                _set_cell_value(ws_data, excel_row, min_col + _TIMELINE_COL_OFFSET_END, t.end_date)
                cm = t.comments
                if cm is not None and str(cm).strip():
                    comments_val: str | None = str(cm).strip()
                else:
                    comments_val = None
                _set_cell_value(
                    ws_data,
                    excel_row,
                    min_col + _TIMELINE_COL_OFFSET_COMMENTS,
                    comments_val,
                )
            else:
                for col in range(min_col, max_col + 1):
                    _set_cell_value(ws_data, excel_row, col, None)

        output_path.parent.mkdir(parents=True, exist_ok=True)
        wb.save(output_path)
    finally:
        wb.close()
