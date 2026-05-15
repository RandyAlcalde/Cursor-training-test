"""Merge review-section markdown overrides into generated kickoff sections (F-11)."""

from __future__ import annotations

from charter_poc.kickoff.context import KickoffGenerationContext
from charter_poc.kickoff.generator import generate_kickoff_deck_content
from charter_poc.manifests.kickoff_template_v1 import KickoffSectionId
from charter_poc.schema.project import GeneratedKickoffSectionContent, SourceFacts

_REVIEW_TO_KICKOFF: dict[str, KickoffSectionId] = {
    "kickoff_overview": KickoffSectionId.PROJECT_OVERVIEW_SLIDE,
    "kickoff_schedule": KickoffSectionId.HIGH_LEVEL_SCHEDULE_SLIDE,
    "kickoff_budget": KickoffSectionId.BUDGET_OVERVIEW_SLIDE,
    "kickoff_risks": KickoffSectionId.KEY_RISKS_SLIDE,
    "kickoff_org": KickoffSectionId.PROJECT_ORGANIZATION_SLIDE,
    "kickoff_cadences": KickoffSectionId.PROJECT_CADENCES_SLIDE,
    "kickoff_next_steps": KickoffSectionId.KEY_NEXT_STEPS_SLIDE,
}


def build_kickoff_sections_for_export(
    facts: SourceFacts,
    section_overrides: dict[str, str],
) -> dict[KickoffSectionId, GeneratedKickoffSectionContent]:
    base = generate_kickoff_deck_content(KickoffGenerationContext(source_facts=facts)).kickoff_sections
    merged = dict(base)
    for review_id, md in section_overrides.items():
        kid = _REVIEW_TO_KICKOFF.get(review_id)
        if kid is None:
            continue
        if md is not None and str(md).strip():
            merged[kid] = GeneratedKickoffSectionContent(body_markdown=str(md).strip())
    return merged
