from __future__ import annotations

from charter_poc.ai.confidence_policy import (
    LOW_SECTION_CONFIDENCE_THRESHOLD,
    apply_low_confidence_fallback,
    assumption_count_from_sections,
    compute_overall_confidence_percent,
)
from charter_poc.ai.guardrails import sanitize_section
from charter_poc.ai.models import AiRequestContext, AiTurnOutput, SectionAiOutput
from charter_poc.ai.protocol import AiProvider


class AiAssistantService:
    """Orchestrates provider output, guardrails, and confidence policy."""

    def __init__(self, provider: AiProvider) -> None:
        self._provider = provider

    def run_turn(self, context: AiRequestContext) -> AiTurnOutput:
        snapshot = context.source_facts.model_copy(deep=True)
        raw_sections = self._provider.generate(context)
        cleaned = [sanitize_section(section, snapshot) for section in raw_sections]

        fallback_applied = False
        final_sections: list[SectionAiOutput] = []
        for section in cleaned:
            if section.section_confidence < LOW_SECTION_CONFIDENCE_THRESHOLD:
                final_sections.append(apply_low_confidence_fallback(section))
                fallback_applied = True
            else:
                final_sections.append(section)

        assumption_count = assumption_count_from_sections(final_sections)
        overall = compute_overall_confidence_percent(
            {s.section_id: s.section_confidence for s in final_sections},
            assumption_count,
        )

        return AiTurnOutput(
            source_facts_snapshot=snapshot,
            sections=final_sections,
            overall_confidence_percent=overall,
            assumption_count=assumption_count,
            fallback_applied=fallback_applied,
        )
