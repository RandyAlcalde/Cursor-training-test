"""Write approved kickoff markdown sections into the official deck template (F-10)."""

from __future__ import annotations

from pathlib import Path
from typing import Callable

from pptx import Presentation
from pptx.shapes.base import BaseShape
from pptx.slide import Slide

from charter_poc.kickoff.markdown_extract import (
    body_without_heading_lines,
    closing_title_line,
    extract_bullet_lines,
    title_slide_parts,
)
from charter_poc.kickoff.pptx_contract import (
    NAME_CADENCES_TABLE,
    NAME_RISKS_TABLE,
    NAME_SCHEDULE_TABLE,
    TABLE_FIRST_DATA_ROW,
    TABLE_HEADER_ROW,
    TABLE_MAX_DATA_ROWS,
)
from charter_poc.manifests.kickoff_template_v1 import (
    KICKOFF_DECK_TEMPLATE_MANIFEST_V1,
    KickoffSectionId,
)
from charter_poc.schema.project import GeneratedKickoffSectionContent


class KickoffExportOverflowError(Exception):
    """Raised when deck content exceeds writable table capacity (no silent truncation)."""

    def __init__(self, violations: list[tuple[str, int, int]]) -> None:
        self.violations = violations
        detail = "; ".join(f"{sid} has {n} rows (max {m})" for sid, n, m in violations)
        super().__init__(detail)


def _slide_section_order() -> list[KickoffSectionId]:
    return [s.section_id for s in KICKOFF_DECK_TEMPLATE_MANIFEST_V1.sections]


def _check_table_overflows(
    sections: dict[KickoffSectionId, GeneratedKickoffSectionContent],
    *,
    max_data_rows: int,
) -> None:
    checks: tuple[KickoffSectionId, ...] = (
        KickoffSectionId.HIGH_LEVEL_SCHEDULE_SLIDE,
        KickoffSectionId.KEY_RISKS_SLIDE,
        KickoffSectionId.PROJECT_CADENCES_SLIDE,
    )
    bad: list[tuple[str, int, int]] = []
    for sid in checks:
        n = len(extract_bullet_lines(sections[sid].body_markdown))
        if n > max_data_rows:
            bad.append((sid.value, n, max_data_rows))
    if bad:
        raise KickoffExportOverflowError(bad)


def _find_shape(slide: Slide, name: str) -> BaseShape | None:
    for sh in slide.shapes:
        if sh.name == name:
            return sh
    return None


def _split_schedule_bullet(line: str) -> tuple[str, str]:
    if " (" in line and line.endswith(")"):
        i = line.index(" (")
        return line[:i].strip(), line[i + 2 : -1].strip()
    return line, ""


def _fill_named_table(
    slide: Slide,
    shape_name: str,
    bullets: list[str],
    *,
    split_fn: Callable[[str], tuple[str, str]],
) -> None:
    sh = _find_shape(slide, shape_name)
    if sh is None or not sh.has_table:
        raise RuntimeError(f"template missing table shape {shape_name!r} on slide")
    tbl = sh.table
    hdr0 = tbl.cell(TABLE_HEADER_ROW, 0).text
    hdr1 = tbl.cell(TABLE_HEADER_ROW, 1).text
    for r in range(TABLE_FIRST_DATA_ROW, TABLE_FIRST_DATA_ROW + TABLE_MAX_DATA_ROWS):
        tbl.cell(r, 0).text = ""
        tbl.cell(r, 1).text = ""
    assert tbl.cell(TABLE_HEADER_ROW, 0).text == hdr0
    assert tbl.cell(TABLE_HEADER_ROW, 1).text == hdr1
    for i, line in enumerate(bullets):
        row = TABLE_FIRST_DATA_ROW + i
        a, b = split_fn(line)
        tbl.cell(row, 0).text = a
        tbl.cell(row, 1).text = b


def _set_body_placeholder(slide: Slide, text: str) -> None:
    slide.placeholders[1].text = text


def export_kickoff_deck_workbook(
    template_path: str | Path,
    output_path: str | Path,
    sections: dict[KickoffSectionId, GeneratedKickoffSectionContent],
    *,
    max_table_data_rows: int = TABLE_MAX_DATA_ROWS,
) -> None:
    """Populate writable areas only; preserve slide count, layout, headers, and static titles.

    Raises:
        KickoffExportOverflowError: schedule / risks / cadences bullets exceed ``max_table_data_rows``.
        KeyError: a ``KickoffSectionId`` is missing from ``sections``.
    """
    template_path = Path(template_path)
    output_path = Path(output_path)
    order = _slide_section_order()
    for sid in order:
        if sid not in sections:
            raise KeyError(f"missing kickoff section {sid!r}")

    _check_table_overflows(sections, max_data_rows=max_table_data_rows)

    prs = Presentation(str(template_path))
    if len(prs.slides) != len(order):
        raise ValueError(
            f"template has {len(prs.slides)} slides; expected {len(order)} for this exporter"
        )

    # --- Slide 0: title
    s0 = prs.slides[0]
    md0 = sections[KickoffSectionId.TITLE_SLIDE].body_markdown
    title, subtitle = title_slide_parts(md0)
    s0.shapes.title.text = title
    s0.placeholders[1].text = subtitle

    # --- Slide 1: agenda
    _set_body_placeholder(
        prs.slides[1], body_without_heading_lines(sections[KickoffSectionId.AGENDA_SLIDE].body_markdown)
    )

    # --- Slide 2: overview
    _set_body_placeholder(
        prs.slides[2],
        body_without_heading_lines(sections[KickoffSectionId.PROJECT_OVERVIEW_SLIDE].body_markdown),
    )

    # --- Slide 3: schedule table
    sched_bullets = extract_bullet_lines(sections[KickoffSectionId.HIGH_LEVEL_SCHEDULE_SLIDE].body_markdown)
    _fill_named_table(prs.slides[3], NAME_SCHEDULE_TABLE, sched_bullets, split_fn=_split_schedule_bullet)

    # --- Slide 4: budget (TBD / warnings preserved in body text)
    _set_body_placeholder(
        prs.slides[4],
        body_without_heading_lines(sections[KickoffSectionId.BUDGET_OVERVIEW_SLIDE].body_markdown),
    )

    # --- Slide 5: risks
    risk_bullets = extract_bullet_lines(sections[KickoffSectionId.KEY_RISKS_SLIDE].body_markdown)
    _fill_named_table(
        prs.slides[5],
        NAME_RISKS_TABLE,
        risk_bullets,
        split_fn=lambda line: (line, ""),
    )

    # --- Slide 6: organization
    _set_body_placeholder(
        prs.slides[6],
        body_without_heading_lines(sections[KickoffSectionId.PROJECT_ORGANIZATION_SLIDE].body_markdown),
    )

    # --- Slide 7: cadences
    cad_bullets = extract_bullet_lines(sections[KickoffSectionId.PROJECT_CADENCES_SLIDE].body_markdown)
    _fill_named_table(
        prs.slides[7],
        NAME_CADENCES_TABLE,
        cad_bullets,
        split_fn=lambda line: (line, ""),
    )

    # --- Slide 8: next steps
    _set_body_placeholder(
        prs.slides[8],
        body_without_heading_lines(sections[KickoffSectionId.KEY_NEXT_STEPS_SLIDE].body_markdown),
    )

    # --- Slide 9: closing
    s9 = prs.slides[9]
    md9 = sections[KickoffSectionId.CLOSING_SLIDE].body_markdown
    s9.shapes.title.text = closing_title_line(md9)
    _set_body_placeholder(s9, body_without_heading_lines(md9))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_path))
