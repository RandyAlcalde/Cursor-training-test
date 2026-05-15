"""Build a 10-slide kickoff template matching KICKOFF_DECK_TEMPLATE_MANIFEST_V1 order (F-10 tests)."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.util import Inches

from charter_poc.kickoff.pptx_contract import (
    NAME_CADENCES_TABLE,
    NAME_RISKS_TABLE,
    NAME_SCHEDULE_TABLE,
)
from charter_poc.manifests.kickoff_template_v1 import KICKOFF_DECK_TEMPLATE_MANIFEST_V1
STATIC_SCHEDULE_TITLE = "STATIC_SCHEDULE_TITLE"
STATIC_SCHEDULE_FOOTER = "STATIC_SCHEDULE_FOOTER"
STATIC_RISKS_TITLE = "STATIC_RISKS_TITLE"
STATIC_CADENCES_TITLE = "STATIC_CADENCES_TITLE"


def build_kickoff_export_template(path: Path) -> None:
    """Write a pptx with 10 slides in manifest order and export hook shape names."""
    prs = Presentation()

    s0 = prs.slides.add_slide(prs.slide_layouts[0])
    s0.shapes.title.text = "KICKOFF_TITLE_PLACEHOLDER"
    s0.placeholders[1].text = "KICKOFF_SUBTITLE_PLACEHOLDER"

    tc = prs.slide_layouts[1]
    blank = prs.slide_layouts[6]

    static_titles = [
        "Agenda (static)",
        "Project overview (static)",
        "Budget overview (static)",
        "Project organization (static)",
        "Key next steps (static)",
    ]

    s1 = prs.slides.add_slide(tc)
    s1.shapes.title.text = static_titles[0]
    s1.placeholders[1].text = "AGENDA_BODY_PLACEHOLDER"

    s2 = prs.slides.add_slide(tc)
    s2.shapes.title.text = static_titles[1]
    s2.placeholders[1].text = "OVERVIEW_BODY_PLACEHOLDER"

    s3 = prs.slides.add_slide(blank)
    st = s3.shapes.add_textbox(Inches(0.4), Inches(0.25), Inches(9), Inches(0.6))
    st.name = STATIC_SCHEDULE_TITLE
    st.text_frame.text = "High level schedule (static)"
    tsh = s3.shapes.add_table(10, 2, Inches(0.4), Inches(1.0), Inches(9), Inches(4.8))
    tsh.name = NAME_SCHEDULE_TABLE
    tbl = tsh.table
    tbl.cell(0, 0).text = "Milestone"
    tbl.cell(0, 1).text = "Timing"
    sf = s3.shapes.add_textbox(Inches(0.4), Inches(6.0), Inches(9), Inches(0.45))
    sf.name = STATIC_SCHEDULE_FOOTER
    sf.text_frame.text = "STATIC_MARKER_DO_NOT_CHANGE"

    s4 = prs.slides.add_slide(tc)
    s4.shapes.title.text = static_titles[2]
    s4.placeholders[1].text = "BUDGET_BODY_PLACEHOLDER"

    s5 = prs.slides.add_slide(blank)
    rt = s5.shapes.add_textbox(Inches(0.4), Inches(0.25), Inches(9), Inches(0.6))
    rt.name = STATIC_RISKS_TITLE
    rt.text_frame.text = "Key risks (static)"
    rsh = s5.shapes.add_table(10, 2, Inches(0.4), Inches(1.0), Inches(9), Inches(4.8))
    rsh.name = NAME_RISKS_TABLE
    rtbl = rsh.table
    rtbl.cell(0, 0).text = "Risk"
    rtbl.cell(0, 1).text = "Notes"

    s6 = prs.slides.add_slide(tc)
    s6.shapes.title.text = static_titles[3]
    s6.placeholders[1].text = "ORG_BODY_PLACEHOLDER"

    s7 = prs.slides.add_slide(blank)
    ct = s7.shapes.add_textbox(Inches(0.4), Inches(0.25), Inches(9), Inches(0.6))
    ct.name = STATIC_CADENCES_TITLE
    ct.text_frame.text = "Project cadences (static)"
    csh = s7.shapes.add_table(10, 2, Inches(0.4), Inches(1.0), Inches(9), Inches(4.8))
    csh.name = NAME_CADENCES_TABLE
    ctbl = csh.table
    ctbl.cell(0, 0).text = "Cadence"
    ctbl.cell(0, 1).text = "When"

    s8 = prs.slides.add_slide(tc)
    s8.shapes.title.text = static_titles[4]
    s8.placeholders[1].text = "NEXT_STEPS_PLACEHOLDER"

    s9 = prs.slides.add_slide(tc)
    s9.shapes.title.text = "CLOSING_TITLE_STATIC"
    s9.placeholders[1].text = "CLOSING_BODY_PLACEHOLDER"

    assert len(prs.slides) == len(KICKOFF_DECK_TEMPLATE_MANIFEST_V1.sections)

    path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(path)
