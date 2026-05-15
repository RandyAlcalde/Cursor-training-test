"""Versioned code-based manifests load with required mappings."""

from pathlib import Path

from charter_poc.manifests.kickoff_template_v1 import KICKOFF_DECK_TEMPLATE_MANIFEST_V1
from charter_poc.manifests.source_charter_v1 import SOURCE_CHARTER_MANIFEST_V1
from charter_poc.manifests.timeline_template_v1 import DETAILED_TIMELINE_TEMPLATE_MANIFEST_V1


REPO_ROOT = Path(__file__).resolve().parents[1]


def test_source_manifest_loads_and_has_required_fields() -> None:
    m = SOURCE_CHARTER_MANIFEST_V1
    assert m.manifest_version
    assert m.workbook_role == "official_charter_template"
    required = {
        "project_name",
        "budget_capital_by_fy",
        "budget_expense_by_fy",
        "budget_year0_by_fy",
        "budget_investments_by_fy",
        "project_npv",
        "five_year_rm_impact",
        "irr",
        "payback_years",
        "portfolio",
        "submitted_by",
        "solution_owner",
        "eit_vp",
        "project_start_date",
        "project_end_date",
        "health_indicator",
        "category",
        "out_of_support_date",
        "project_description",
        "risk_of_not_doing",
    }
    got = {x.field_id for x in m.mappings}
    assert required == got


def test_source_mappings_match_backlog_cells() -> None:
    m = SOURCE_CHARTER_MANIFEST_V1
    by_id = {x.field_id: x for x in m.mappings}
    assert by_id["project_name"].sheet == "Sheet1"
    assert by_id["project_name"].range_a1 == "B3:D3"
    assert by_id["project_name"].anchor_a1 == "B3"
    assert by_id["budget_capital_by_fy"].range_a1 == "B6:D6"
    assert by_id["project_npv"].range_a1 == "G5"
    assert by_id["project_npv"].anchor_a1 == "G5"
    assert by_id["project_description"].range_a1 == "B16:L16"
    assert by_id["project_description"].anchor_a1 == "B16"
    assert by_id["risk_of_not_doing"].range_a1 == "B18:L18"
    assert by_id["risk_of_not_doing"].anchor_a1 == "B18"


def test_timeline_output_manifest_ranges() -> None:
    m = DETAILED_TIMELINE_TEMPLATE_MANIFEST_V1
    assert m.manifest_version
    assert m.template_role == "detailed_timeline_workbook"
    by_id = {x.field_id: x for x in m.write_mappings}
    assert by_id["project_name"].range_a1 == "C2:E2"
    assert by_id["project_name"].anchor_a1 == "C2"
    assert by_id["funding_display_value"].range_a1 == "C3:E3"
    assert by_id["project_start_date"].range_a1 == "C4:E4"
    assert by_id["project_end_date"].range_a1 == "C5:E5"
    assert by_id["timeline_rows"].range_a1 == "B8:F265"


def test_kickoff_manifest_has_required_sections_in_order() -> None:
    m = KICKOFF_DECK_TEMPLATE_MANIFEST_V1
    assert m.manifest_version
    assert m.template_role == "kickoff_deck"
    ids = [s.section_id for s in m.sections]
    assert ids == [
        "title_slide",
        "agenda_slide",
        "project_overview_slide",
        "high_level_schedule_slide",
        "budget_overview_slide",
        "key_risks_slide",
        "project_organization_slide",
        "project_cadences_slide",
        "key_next_steps_slide",
        "closing_slide",
    ]
    titles = [s.display_name for s in m.sections]
    assert "Title slide" in titles[0]
    assert "Closing slide" in titles[-1]


def test_fixture_templates_exist_on_disk() -> None:
    src = REPO_ROOT / SOURCE_CHARTER_MANIFEST_V1.fixture_template_path
    tl = REPO_ROOT / DETAILED_TIMELINE_TEMPLATE_MANIFEST_V1.fixture_template_path
    ko = REPO_ROOT / KICKOFF_DECK_TEMPLATE_MANIFEST_V1.fixture_template_path
    assert src.is_file(), f"missing {src}"
    assert tl.is_file(), f"missing {tl}"
    assert ko.is_file(), f"missing {ko}"
