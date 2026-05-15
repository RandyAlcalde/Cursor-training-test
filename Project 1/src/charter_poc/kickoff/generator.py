from __future__ import annotations

from charter_poc.kickoff.budget_policy import resolve_budget_overview_markdown
from charter_poc.kickoff.constants import DECK_TABLE_MAX_ROWS
from charter_poc.kickoff.context import KickoffDeckGenerationResult, KickoffGenerationContext
from charter_poc.manifests.kickoff_template_v1 import KickoffSectionId
from charter_poc.schema.project import GeneratedKickoffSectionContent, SourceFacts


def _tbd_role(value: str | None) -> str:
    if value is None:
        return "TBD"
    s = str(value).strip()
    return s if s else "TBD"


def _slice_table_rows(lines: list[str], *, label: str, warnings: list[str]) -> list[str]:
    if len(lines) <= DECK_TABLE_MAX_ROWS:
        return lines
    warnings.append(f"{label} truncated to {DECK_TABLE_MAX_ROWS} rows for the kickoff deck table.")
    return lines[:DECK_TABLE_MAX_ROWS]


def _markdown_bullets(rows: list[str]) -> str:
    return "\n".join(f"- {r}" for r in rows) if rows else "- TBD"


def _default_risk_lines(facts: SourceFacts) -> list[str]:
    r = facts.risk_of_not_doing
    if r is None or not str(r).strip():
        return ["TBD — risk of not doing not captured in charter."]
    text = str(r).replace(";", "\n")
    parts = [p.strip() for p in text.splitlines() if p.strip()]
    return parts if parts else ["TBD — risk of not doing not captured in charter."]


def _title_slide(facts: SourceFacts) -> str:
    return (
        "## Title slide (template structure preserved)\n"
        f"**Project name:** {_tbd_role(facts.project_name)}\n"
        f"**Submitted by:** {_tbd_role(facts.submitted_by)}\n"
        f"**Solution owner:** {_tbd_role(facts.solution_owner)}\n"
        f"**EIT VP:** {_tbd_role(facts.eit_vp)}\n"
    )


def _agenda_slide() -> str:
    return (
        "## Agenda (template — slide 2)\n"
        "Topics follow the fixed deck order; named roles below stay **TBD** until confirmed.\n"
        "1. Welcome and introductions\n"
        "2. Project overview\n"
        "3. High-level schedule\n"
        "4. Budget overview\n"
        "5. Key risks\n"
        "6. Project organization\n"
        "7. Project cadences\n"
        "8. Key next steps\n"
        "9. Closing remarks\n"
        "**Facilitator:** TBD\n"
        "**Note-taker:** TBD\n"
    )


def _project_overview_slide(facts: SourceFacts) -> str:
    desc = facts.project_description
    body = (
        str(desc).strip()
        if desc is not None and str(desc).strip()
        else "TBD — project description not captured from charter."
    )
    return (
        "## Project overview (template — slide 3)\n"
        f"{body}\n"
        "**Named dependencies / SMEs:** TBD\n"
    )


def _schedule_slide(lines: list[str], warnings: list[str]) -> str:
    rows = _slice_table_rows(lines, label="Schedule summary", warnings=warnings)
    if not rows:
        rows = ["TBD — no approved schedule summary rows were supplied for the deck table."]
    return "## High level schedule (template — slide 4)\n" + _markdown_bullets(rows)


def _risks_slide(lines: list[str], warnings: list[str]) -> str:
    rows = _slice_table_rows(lines, label="Key risks", warnings=warnings)
    return "## Key risks (template — slide 6)\n" + _markdown_bullets(rows)


def _organization_slide(facts: SourceFacts) -> str:
    return (
        "## Project organization (template — slide 7)\n"
        "Named roles use charter values when present; otherwise **TBD**.\n"
        f"- **Submitted by:** {_tbd_role(facts.submitted_by)}\n"
        f"- **Solution owner:** {_tbd_role(facts.solution_owner)}\n"
        f"- **EIT VP:** {_tbd_role(facts.eit_vp)}\n"
        "- **Extended team / SMEs:** TBD\n"
    )


def _cadences_slide(lines: list[str], warnings: list[str]) -> str:
    base = list(lines) if lines else ["TBD — confirm recurring project cadences with sponsor."]
    rows = _slice_table_rows(base, label="Project cadences", warnings=warnings)
    return "## Project cadences (template — slide 8)\n" + _markdown_bullets(rows)


def _next_steps_slide(lines: list[str]) -> str:
    rows = (
        list(lines)
        if lines
        else ["TBD — define next steps after charter validation and stakeholder review."]
    )
    return "## Key next steps (template — slide 9)\n" + _markdown_bullets(rows)


def _closing_slide(facts: SourceFacts) -> str:
    name = _tbd_role(facts.project_name)
    return (
        "## Closing (template — slide 10)\n"
        f"**Closing title:** {name} — project kickoff\n"
        "**Thank you**\n"
    )


def generate_kickoff_deck_content(ctx: KickoffGenerationContext) -> KickoffDeckGenerationResult:
    """Build kickoff section bodies matching manifest slide ids (F-08, no PPTX)."""
    facts = ctx.source_facts
    warnings: list[str] = []

    schedule_lines = list(ctx.schedule_table_lines)
    risk_lines = list(ctx.risk_table_lines) if ctx.risk_table_lines else _default_risk_lines(facts)
    cadence_lines = list(ctx.cadence_table_lines)
    next_lines = list(ctx.next_step_lines)

    budget_md, budget_warnings = resolve_budget_overview_markdown(
        facts, confirmed_field_id=ctx.confirmed_budget_field_id
    )
    warnings.extend(budget_warnings)

    sections: dict[KickoffSectionId, GeneratedKickoffSectionContent] = {
        KickoffSectionId.TITLE_SLIDE: GeneratedKickoffSectionContent(body_markdown=_title_slide(facts)),
        KickoffSectionId.AGENDA_SLIDE: GeneratedKickoffSectionContent(body_markdown=_agenda_slide()),
        KickoffSectionId.PROJECT_OVERVIEW_SLIDE: GeneratedKickoffSectionContent(
            body_markdown=_project_overview_slide(facts)
        ),
        KickoffSectionId.HIGH_LEVEL_SCHEDULE_SLIDE: GeneratedKickoffSectionContent(
            body_markdown=_schedule_slide(schedule_lines, warnings)
        ),
        KickoffSectionId.BUDGET_OVERVIEW_SLIDE: GeneratedKickoffSectionContent(body_markdown=budget_md),
        KickoffSectionId.KEY_RISKS_SLIDE: GeneratedKickoffSectionContent(
            body_markdown=_risks_slide(risk_lines, warnings)
        ),
        KickoffSectionId.PROJECT_ORGANIZATION_SLIDE: GeneratedKickoffSectionContent(
            body_markdown=_organization_slide(facts)
        ),
        KickoffSectionId.PROJECT_CADENCES_SLIDE: GeneratedKickoffSectionContent(
            body_markdown=_cadences_slide(cadence_lines, warnings)
        ),
        KickoffSectionId.KEY_NEXT_STEPS_SLIDE: GeneratedKickoffSectionContent(
            body_markdown=_next_steps_slide(next_lines)
        ),
        KickoffSectionId.CLOSING_SLIDE: GeneratedKickoffSectionContent(body_markdown=_closing_slide(facts)),
    }

    return KickoffDeckGenerationResult(kickoff_sections=sections, warnings=warnings)
