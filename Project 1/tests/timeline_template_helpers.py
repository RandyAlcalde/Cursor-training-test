"""Build detailed timeline workbook fixtures matching DETAILED_TIMELINE_TEMPLATE_MANIFEST_V1."""

from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import PatternFill

from charter_poc.manifests.timeline_template_v1 import DETAILED_TIMELINE_TEMPLATE_MANIFEST_V1


def build_detailed_timeline_template_workbook(path: Path) -> frozenset[str]:
    """Write a template with required merges, header row, and A8:A265 numbering. Returns merge refs."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Sheet1"

    for m in DETAILED_TIMELINE_TEMPLATE_MANIFEST_V1.write_mappings:
        if m.field_id == "timeline_rows":
            continue
        if ":" in m.range_a1:
            ws.merge_cells(m.range_a1)

    ws["B7"] = "Task"
    ws["C7"] = "Duration"
    ws["D7"] = "Start"
    ws["E7"] = "End"
    ws["F7"] = "Comments"

    yellow = PatternFill(fill_type="solid", fgColor="FFFFFF00")
    for excel_row in range(8, 266):
        ws.cell(row=excel_row, column=1, value=excel_row - 7)
        ws.cell(row=excel_row, column=2).fill = yellow

    merges = frozenset({str(r) for r in ws.merged_cells.ranges})
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
    return merges
