from __future__ import annotations

from charter_poc.ai.models import SectionAiOutput, SuggestionItem

LOW_SECTION_CONFIDENCE_THRESHOLD: float = 45.0
ASSUMPTION_PENALTY_POINTS: float = 4.0

FALLBACK_SUGGESTION = (
    "TBD — confidence was low; please provide or confirm this content manually."
)
FALLBACK_QUESTION = "Can you confirm the charter facts in the workbook before we draft this section?"


def assumption_count_from_sections(sections: list[SectionAiOutput]) -> int:
    return sum(1 for sec in sections for s in sec.suggestions if s.is_assumption)


def compute_overall_confidence_percent(
    section_scores: dict[str, float],
    assumption_count: int,
    *,
    assumption_penalty_points: float = ASSUMPTION_PENALTY_POINTS,
) -> float:
    """Deterministic aggregate score: average section confidence minus assumption penalty."""
    if not section_scores:
        return 0.0
    avg = sum(section_scores.values()) / len(section_scores)
    overall = avg - assumption_penalty_points * assumption_count
    clamped = max(0.0, min(100.0, overall))
    return round(clamped, 2)


def apply_low_confidence_fallback(section: SectionAiOutput) -> SectionAiOutput:
    """Replace model text with explicit TBD and force user confirmation questions."""
    questions = list(dict.fromkeys([*section.questions, FALLBACK_QUESTION]))
    return SectionAiOutput(
        section_id=section.section_id,
        questions=questions,
        suggestions=[
            SuggestionItem(text=FALLBACK_SUGGESTION, is_assumption=True),
        ],
        section_confidence=min(section.section_confidence, LOW_SECTION_CONFIDENCE_THRESHOLD),
    )
