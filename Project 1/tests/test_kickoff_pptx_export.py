"""F-10 Kickoff deck PowerPoint export."""

from __future__ import annotations

from pathlib import Path

import pytest
from pptx import Presentation

from charter_poc.export.kickoff_pptx import KickoffExportOverflowError, export_kickoff_deck_workbook
from charter_poc.kickoff.context import KickoffGenerationContext
from charter_poc.kickoff.generator import generate_kickoff_deck_content
from charter_poc.kickoff.pptx_contract import NAME_RISKS_TABLE, NAME_SCHEDULE_TABLE
from charter_poc.manifests.kickoff_template_v1 import KickoffSectionId
from charter_poc.schema.project import GeneratedKickoffSectionContent, SourceFacts

from tests.kickoff_pptx_helpers import (
    STATIC_RISKS_TITLE,
    STATIC_SCHEDULE_FOOTER,
    STATIC_SCHEDULE_TITLE,
    build_kickoff_export_template,
)


@pytest.fixture
def kickoff_template_path(tmp_path: Path) -> Path:
    p = tmp_path / "kickoff_deck_template.pptx"
    build_kickoff_export_template(p)
    return p


def _find_shape(slide, name: str):
    for sh in slide.shapes:
        if sh.name == name:
            return sh
    raise KeyError(name)


def _table(slide, table_name: str):
    sh = _find_shape(slide, table_name)
    assert sh.has_table
    return sh.table


def _body_text(slide) -> str:
    return slide.placeholders[1].text


def _sections_from_context(ctx: KickoffGenerationContext) -> dict:
    return dict(generate_kickoff_deck_content(ctx).kickoff_sections)


def test_exported_pptx_opens_successfully(kickoff_template_path: Path, tmp_path: Path) -> None:
    out = tmp_path / "out.pptx"
    sections = _sections_from_context(
        KickoffGenerationContext(source_facts=SourceFacts(project_name="OpenTest"))
    )
    export_kickoff_deck_workbook(kickoff_template_path, out, sections)
    prs = Presentation(out)
    try:
        assert len(prs.slides) == 10
    finally:
        del prs


def test_title_slide_placeholders_replaced(kickoff_template_path: Path, tmp_path: Path) -> None:
    sections = _sections_from_context(
        KickoffGenerationContext(
            source_facts=SourceFacts(
                project_name="Helios",
                submitted_by="Pat",
                solution_owner="Sam",
                eit_vp="Jordan",
            )
        )
    )
    out = tmp_path / "out.pptx"
    export_kickoff_deck_workbook(kickoff_template_path, out, sections)
    prs = Presentation(out)
    try:
        s0 = prs.slides[0]
        assert s0.shapes.title.text == "Helios"
        sub = s0.placeholders[1].text
        assert "Pat" in sub and "Sam" in sub and "Jordan" in sub
    finally:
        del prs


def test_schedule_table_rows_without_altering_headers(kickoff_template_path: Path, tmp_path: Path) -> None:
    ctx = KickoffGenerationContext(
        source_facts=SourceFacts(project_name="Sched"),
        schedule_table_lines=(
            "Alpha (week 1; 5d)",
            "Beta (week 2; 3d)",
        ),
    )
    sections = _sections_from_context(ctx)
    out = tmp_path / "out.pptx"
    export_kickoff_deck_workbook(kickoff_template_path, out, sections)
    prs = Presentation(out)
    try:
        tbl = _table(prs.slides[3], NAME_SCHEDULE_TABLE)
        assert tbl.cell(0, 0).text == "Milestone"
        assert tbl.cell(0, 1).text == "Timing"
        assert tbl.cell(1, 0).text == "Alpha"
        assert "week 1" in tbl.cell(1, 1).text
        assert tbl.cell(2, 0).text == "Beta"
    finally:
        del prs


def test_risk_table_rows_without_altering_headers(kickoff_template_path: Path, tmp_path: Path) -> None:
    sections = dict(
        generate_kickoff_deck_content(
            KickoffGenerationContext(
                source_facts=SourceFacts(
                    project_name="R",
                    risk_of_not_doing="First risk.; Second risk.",
                )
            )
        ).kickoff_sections
    )
    out = tmp_path / "out.pptx"
    export_kickoff_deck_workbook(kickoff_template_path, out, sections)
    prs = Presentation(out)
    try:
        tbl = _table(prs.slides[5], NAME_RISKS_TABLE)
        assert tbl.cell(0, 0).text == "Risk"
        assert tbl.cell(0, 1).text == "Notes"
        assert "First risk" in tbl.cell(1, 0).text
        assert "Second risk" in tbl.cell(2, 0).text
    finally:
        del prs


def test_organization_roles_use_tbd_when_missing(kickoff_template_path: Path, tmp_path: Path) -> None:
    sections = _sections_from_context(
        KickoffGenerationContext(source_facts=SourceFacts(project_name="OrgX"))
    )
    out = tmp_path / "out.pptx"
    export_kickoff_deck_workbook(kickoff_template_path, out, sections)
    prs = Presentation(out)
    try:
        body = _body_text(prs.slides[6])
        assert body.count("TBD") >= 2
        assert "Solution owner" in body
    finally:
        del prs


def test_budget_slide_shows_tbd_when_ambiguous(kickoff_template_path: Path, tmp_path: Path) -> None:
    sections = _sections_from_context(
        KickoffGenerationContext(
            source_facts=SourceFacts(
                project_name="Bud",
                budget_capital_by_fy="100",
                budget_expense_by_fy="200",
            )
        )
    )
    out = tmp_path / "out.pptx"
    export_kickoff_deck_workbook(kickoff_template_path, out, sections)
    prs = Presentation(out)
    try:
        body = _body_text(prs.slides[4])
        assert "TBD" in body
        assert "confirm" in body.lower() or "ambiguous" in body.lower()
    finally:
        del prs


def test_overflow_detected_before_export(kickoff_template_path: Path, tmp_path: Path) -> None:
    base = _sections_from_context(KickoffGenerationContext(source_facts=SourceFacts(project_name="O")))
    bullets = "\n".join(f"- Row {i}" for i in range(10))
    bad_md = f"## High level schedule (template — slide 4)\n{bullets}"
    base[KickoffSectionId.HIGH_LEVEL_SCHEDULE_SLIDE] = GeneratedKickoffSectionContent(body_markdown=bad_md)
    with pytest.raises(KickoffExportOverflowError) as exc:
        export_kickoff_deck_workbook(kickoff_template_path, tmp_path / "x.pptx", base)
    assert exc.value.violations[0][0] == KickoffSectionId.HIGH_LEVEL_SCHEDULE_SLIDE.value
    assert exc.value.violations[0][1] == 10


def test_static_template_text_outside_writable_areas_unchanged(
    kickoff_template_path: Path, tmp_path: Path
) -> None:
    prs0 = Presentation(kickoff_template_path)
    try:
        agenda_title_before = prs0.slides[1].shapes.title.text
        schedule_title_before = _find_shape(prs0.slides[3], STATIC_SCHEDULE_TITLE).text_frame.text
        schedule_foot_before = _find_shape(prs0.slides[3], STATIC_SCHEDULE_FOOTER).text_frame.text
        risks_title_before = _find_shape(prs0.slides[5], STATIC_RISKS_TITLE).text_frame.text
    finally:
        del prs0

    sections = _sections_from_context(KickoffGenerationContext(source_facts=SourceFacts(project_name="St")))
    out = tmp_path / "out.pptx"
    export_kickoff_deck_workbook(kickoff_template_path, out, sections)

    prs1 = Presentation(out)
    try:
        assert prs1.slides[1].shapes.title.text == agenda_title_before
        assert _find_shape(prs1.slides[3], STATIC_SCHEDULE_TITLE).text_frame.text == schedule_title_before
        assert _find_shape(prs1.slides[3], STATIC_SCHEDULE_FOOTER).text_frame.text == schedule_foot_before
        assert schedule_foot_before == "STATIC_MARKER_DO_NOT_CHANGE"
        assert _find_shape(prs1.slides[5], STATIC_RISKS_TITLE).text_frame.text == risks_title_before
    finally:
        del prs1
