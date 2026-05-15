from __future__ import annotations

from enum import StrEnum

from charter_poc.ai.models import AiRequestContext, SectionAiOutput, SuggestionItem
from charter_poc.manifests.kickoff_template_v1 import KickoffSectionId


class FakeProviderProfile(StrEnum):
    HIGH_CONFIDENCE = "high_confidence"
    LOW_CONFIDENCE = "low_confidence"
    HALLUCINATING = "hallucinating"


class FakeAiProvider:
    """Deterministic stand-in for integration tests and local demos."""

    def __init__(self, profile: FakeProviderProfile = FakeProviderProfile.HIGH_CONFIDENCE) -> None:
        self._profile = profile

    def generate(self, context: AiRequestContext) -> list[SectionAiOutput]:
        return [self._section(sid, context) for sid in context.section_ids]

    def _section(self, sid: KickoffSectionId, context: AiRequestContext) -> SectionAiOutput:
        name = context.source_facts.project_name or "TBD"
        if self._profile == FakeProviderProfile.HALLUCINATING and sid == KickoffSectionId.KEY_RISKS_SLIDE:
            return SectionAiOutput(
                section_id=sid.value,
                questions=["Should we escalate to Sarah Johnson immediately?"],
                suggestions=[
                    SuggestionItem(
                        text="Escalate to Sarah Johnson before approving PO-99999.",
                        is_assumption=False,
                    ),
                    SuggestionItem(
                        text="ACME Corp will sponsor the remediation budget at $250,000.",
                        is_assumption=False,
                    ),
                ],
                section_confidence=92.0,
            )

        if self._profile == FakeProviderProfile.LOW_CONFIDENCE and sid == KickoffSectionId.BUDGET_OVERVIEW_SLIDE:
            return SectionAiOutput(
                section_id=sid.value,
                questions=["What funding line items are confirmed in the charter?"],
                suggestions=[
                    SuggestionItem(
                        text="Mirror the charter budget tables verbatim in the slide notes.",
                        is_assumption=False,
                    )
                ],
                section_confidence=22.0,
            )

        if self._profile == FakeProviderProfile.LOW_CONFIDENCE:
            return SectionAiOutput(
                section_id=sid.value,
                questions=[f"Any constraints for {name} beyond the charter text?"],
                suggestions=[
                    SuggestionItem(
                        text=f"Use the charter description for {name} without adding new metrics.",
                        is_assumption=False,
                    )
                ],
                section_confidence=72.0,
            )

        # HIGH_CONFIDENCE default
        return SectionAiOutput(
            section_id=sid.value,
            questions=[f"What timeline risks should {name} highlight?"],
            suggestions=[
                SuggestionItem(
                    text=f"Summarize scope for {name} using only the uploaded charter wording.",
                    is_assumption=False,
                ),
                SuggestionItem(
                    text="Flag open dependencies as assumptions until the PM confirms them.",
                    is_assumption=True,
                ),
            ],
            section_confidence=88.0,
        )
