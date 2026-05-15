"""F-08 Kickoff deck content generator (internal model, no PPTX)."""

from charter_poc.kickoff.generator import generate_kickoff_deck_content
from charter_poc.kickoff.context import KickoffGenerationContext
from charter_poc.manifests.kickoff_template_v1 import KickoffSectionId
from charter_poc.schema.project import SourceFacts


def _bullet_lines(text: str) -> list[str]:
    return [ln[2:].strip() for ln in text.splitlines() if ln.strip().startswith("- ")]


def test_title_slide_uses_project_name_and_role_fields() -> None:
    facts = SourceFacts(
        project_name="Phoenix",
        submitted_by="Pat Submitter",
        solution_owner="Sam Owner",
        eit_vp=None,
    )
    ctx = KickoffGenerationContext(source_facts=facts)
    result = generate_kickoff_deck_content(ctx)
    body = result.kickoff_sections[KickoffSectionId.TITLE_SLIDE].body_markdown
    assert "Phoenix" in body
    assert "Pat Submitter" in body
    assert "Sam Owner" in body
    assert "EIT VP" in body or "EIT" in body
    assert "TBD" in body


def test_missing_people_fields_render_as_tbd_on_title() -> None:
    facts = SourceFacts(project_name="Omega", submitted_by=None, solution_owner=None, eit_vp=None)
    ctx = KickoffGenerationContext(source_facts=facts)
    result = generate_kickoff_deck_content(ctx)
    body = result.kickoff_sections[KickoffSectionId.TITLE_SLIDE].body_markdown
    assert body.count("TBD") >= 3


def test_schedule_section_never_exceeds_nine_table_rows() -> None:
    lines = [f"Milestone {i} — week {i}" for i in range(1, 25)]
    ctx = KickoffGenerationContext(
        source_facts=SourceFacts(project_name="X"),
        schedule_table_lines=lines,
    )
    result = generate_kickoff_deck_content(ctx)
    bullets = _bullet_lines(result.kickoff_sections[KickoffSectionId.HIGH_LEVEL_SCHEDULE_SLIDE].body_markdown)
    assert len(bullets) == 9
    assert any("truncated" in w.lower() for w in result.warnings)


def test_risk_summary_never_exceeds_nine_rows() -> None:
    lines = [f"Risk item {i}" for i in range(1, 20)]
    ctx = KickoffGenerationContext(
        source_facts=SourceFacts(project_name="X", risk_of_not_doing="ignored when lines provided"),
        risk_table_lines=lines,
    )
    result = generate_kickoff_deck_content(ctx)
    bullets = _bullet_lines(result.kickoff_sections[KickoffSectionId.KEY_RISKS_SLIDE].body_markdown)
    assert len(bullets) == 9


def test_cadence_summary_never_exceeds_nine_rows() -> None:
    lines = [f"Cadence {i}" for i in range(1, 15)]
    ctx = KickoffGenerationContext(
        source_facts=SourceFacts(project_name="X"),
        cadence_table_lines=lines,
    )
    result = generate_kickoff_deck_content(ctx)
    bullets = _bullet_lines(result.kickoff_sections[KickoffSectionId.PROJECT_CADENCES_SLIDE].body_markdown)
    assert len(bullets) == 9


def test_ambiguous_budget_without_confirmation_is_tbd_with_warning() -> None:
    facts = SourceFacts(
        project_name="Zulu",
        budget_capital_by_fy="100",
        budget_expense_by_fy="200",
    )
    ctx = KickoffGenerationContext(source_facts=facts, confirmed_budget_field_id=None)
    result = generate_kickoff_deck_content(ctx)
    budget_body = result.kickoff_sections[KickoffSectionId.BUDGET_OVERVIEW_SLIDE].body_markdown
    assert "TBD" in budget_body
    assert any("budget" in w.lower() and ("confirm" in w.lower() or "ambiguous" in w.lower()) for w in result.warnings)


def test_explicit_budget_confirmation_selects_one_line() -> None:
    facts = SourceFacts(
        project_name="Zulu",
        budget_capital_by_fy="Cap line",
        budget_expense_by_fy="Exp line",
    )
    ctx = KickoffGenerationContext(
        source_facts=facts,
        confirmed_budget_field_id="budget_expense_by_fy",
    )
    result = generate_kickoff_deck_content(ctx)
    budget_body = result.kickoff_sections[KickoffSectionId.BUDGET_OVERVIEW_SLIDE].body_markdown
    assert "Exp line" in budget_body
    assert "Cap line" not in budget_body
    assert not any("ambiguous" in w.lower() for w in result.warnings)


def test_all_manifest_sections_present() -> None:
    ctx = KickoffGenerationContext(source_facts=SourceFacts())
    result = generate_kickoff_deck_content(ctx)
    for sid in KickoffSectionId:
        assert sid in result.kickoff_sections
        assert result.kickoff_sections[sid].body_markdown.strip() != ""
