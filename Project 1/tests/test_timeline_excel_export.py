"""F-09 Detailed timeline Excel export."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest
from openpyxl import load_workbook
from openpyxl.cell.cell import MergedCell

from charter_poc.export.timeline_xlsx import export_detailed_timeline_workbook
from charter_poc.schema.project import TimelineTemplateWriteValues
from charter_poc.schema.timeline_content import TimelineContentRow

from tests.timeline_template_helpers import build_detailed_timeline_template_workbook


@pytest.fixture
def timeline_template_path(tmp_path: Path) -> Path:
    p = tmp_path / "detailed_timeline_template.xlsx"
    build_detailed_timeline_template_workbook(p)
    return p


def _merge_snapshot(path: Path) -> frozenset[str]:
    wb = load_workbook(path)
    try:
        ws = wb.active
        return frozenset({str(r) for r in ws.merged_cells.ranges})
    finally:
        wb.close()


def test_exported_workbook_opens_successfully(timeline_template_path: Path, tmp_path: Path) -> None:
    out = tmp_path / "out.xlsx"
    export_detailed_timeline_workbook(
        timeline_template_path,
        out,
        TimelineTemplateWriteValues(project_name="X"),
        (),
    )
    wb = load_workbook(out)
    try:
        assert wb.active.title == "Sheet1"
    finally:
        wb.close()


def test_merged_header_cells_retain_merge_structure(timeline_template_path: Path, tmp_path: Path) -> None:
    before = _merge_snapshot(timeline_template_path)
    out = tmp_path / "out.xlsx"
    export_detailed_timeline_workbook(
        timeline_template_path,
        out,
        TimelineTemplateWriteValues(project_name="P"),
        (),
    )
    after = _merge_snapshot(out)
    assert before == after
    assert "C2:E2" in after
    assert "C3:E3" in after


def test_header_values_written_to_correct_anchors(timeline_template_path: Path, tmp_path: Path) -> None:
    out = tmp_path / "out.xlsx"
    header = TimelineTemplateWriteValues(
        project_name="Helios",
        funding_display_value="FY26 Opex — confirmed",
        project_start_date=date(2026, 3, 1),
        project_end_date=date(2026, 11, 30),
    )
    export_detailed_timeline_workbook(timeline_template_path, out, header, ())
    wb = load_workbook(out, data_only=True)
    try:
        ws = wb["Sheet1"]
        assert ws["C2"].value == "Helios"
        assert ws["C3"].value == "FY26 Opex — confirmed"
        assert ws["C4"].value == date(2026, 3, 1)
        assert ws["C5"].value == date(2026, 11, 30)
    finally:
        wb.close()


def test_timeline_rows_populate_expected_row_range(timeline_template_path: Path, tmp_path: Path) -> None:
    rows = [
        TimelineContentRow(
            id="1",
            task_description="Discovery",
            duration_display="2 wk",
            start_date=date(2026, 3, 2),
            end_date=date(2026, 3, 13),
            comments="Internal",
            is_assumption=True,
            confidence=40.0,
        ),
        TimelineContentRow(
            id="2",
            task_description="Build",
            duration_display="4 wk",
            start_date=date(2026, 3, 16),
            end_date=date(2026, 4, 10),
            comments="",
            is_assumption=False,
            confidence=70.0,
        ),
    ]
    out = tmp_path / "out.xlsx"
    export_detailed_timeline_workbook(
        timeline_template_path,
        out,
        TimelineTemplateWriteValues(project_name="Z"),
        rows,
    )
    wb = load_workbook(out, data_only=True)
    try:
        ws = wb["Sheet1"]
        assert ws["B8"].value == "Discovery"
        assert ws["C8"].value == "2 wk"
        assert ws["D8"].value == date(2026, 3, 2)
        assert ws["E8"].value == date(2026, 3, 13)
        assert ws["F8"].value == "Internal"
        assert ws["B9"].value == "Build"
        assert ws["F9"].value is None or ws["F9"].value == ""
    finally:
        wb.close()


def test_numbering_column_remains_intact(timeline_template_path: Path, tmp_path: Path) -> None:
    out = tmp_path / "out.xlsx"
    export_detailed_timeline_workbook(
        timeline_template_path,
        out,
        TimelineTemplateWriteValues(project_name="N"),
        [
            TimelineContentRow(
                id="a",
                task_description="Only row",
                duration_display="1d",
                start_date=None,
                end_date=None,
                comments="",
                is_assumption=False,
                confidence=50.0,
            )
        ],
    )
    wb = load_workbook(out, data_only=True)
    try:
        ws = wb["Sheet1"]
        assert ws["A8"].value == 1
        assert ws["A9"].value == 2
        assert ws["A265"].value == 258
    finally:
        wb.close()


def test_unused_rows_remain_blank_and_formatting_preserved(
    timeline_template_path: Path, tmp_path: Path
) -> None:
    wb0 = load_workbook(timeline_template_path)
    try:
        fill_before = wb0["Sheet1"].cell(row=20, column=2).fill
    finally:
        wb0.close()

    out = tmp_path / "out.xlsx"
    export_detailed_timeline_workbook(
        timeline_template_path,
        out,
        TimelineTemplateWriteValues(project_name="Fmt"),
        [
            TimelineContentRow(
                id="only",
                task_description="Row one",
                duration_display="1d",
                start_date=None,
                end_date=None,
                comments="",
                is_assumption=False,
                confidence=50.0,
            )
        ],
    )
    wb = load_workbook(out)
    try:
        ws = wb["Sheet1"]
        assert ws["B20"].value is None or ws["B20"].value == ""
        assert ws["C20"].value is None or ws["C20"].value == ""
        assert not isinstance(ws["B20"], MergedCell)
        fill_after = ws.cell(row=20, column=2).fill
        assert fill_before.fill_type == "solid"
        assert fill_after.fill_type == fill_before.fill_type == "solid"
    finally:
        wb.close()


def test_rejects_more_than_manifest_row_capacity(timeline_template_path: Path, tmp_path: Path) -> None:
    rows = [
        TimelineContentRow(
            id=str(i),
            task_description=f"T{i}",
            duration_display="1d",
            start_date=None,
            end_date=None,
            comments="",
            is_assumption=False,
            confidence=50.0,
        )
        for i in range(259)
    ]
    with pytest.raises(ValueError, match="258"):
        export_detailed_timeline_workbook(
            timeline_template_path,
            tmp_path / "bad.xlsx",
            TimelineTemplateWriteValues(),
            rows,
        )
