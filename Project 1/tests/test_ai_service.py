"""AI assistant service: provider abstraction, guardrails, confidence policy."""

from __future__ import annotations

from charter_poc.ai.confidence_policy import (
    LOW_SECTION_CONFIDENCE_THRESHOLD,
    assumption_count_from_sections,
    compute_overall_confidence_percent,
)
from charter_poc.ai.fake_provider import FakeAiProvider, FakeProviderProfile
from charter_poc.ai.models import AiRequestContext, SuggestionItem
from charter_poc.ai.service import AiAssistantService
from charter_poc.manifests.kickoff_template_v1 import KickoffSectionId
from charter_poc.schema.project import SourceFacts


def _minimal_facts(**kwargs: str | None) -> SourceFacts:
    base: dict[str, str | None] = {
        "project_name": "Phoenix",
        "portfolio": "Digital",
        "project_description": "Upgrade core systems.",
    }
    base.update(kwargs)
    return SourceFacts.model_validate(base)


def test_high_confidence_suggestions_use_expected_structure() -> None:
    facts = _minimal_facts()
    svc = AiAssistantService(provider=FakeAiProvider(FakeProviderProfile.HIGH_CONFIDENCE))
    out = svc.run_turn(
        AiRequestContext(
            source_facts=facts,
            section_ids=(KickoffSectionId.PROJECT_OVERVIEW_SLIDE,),
        )
    )
    assert len(out.sections) == 1
    sec = out.sections[0]
    assert sec.section_id == KickoffSectionId.PROJECT_OVERVIEW_SLIDE.value
    assert sec.questions
    assert sec.suggestions
    assert all(isinstance(s, SuggestionItem) for s in sec.suggestions)
    assert all(isinstance(s.is_assumption, bool) for s in sec.suggestions)
    assert 0 <= sec.section_confidence <= 100
    assert out.fallback_applied is False


def test_low_confidence_triggers_explicit_fallback() -> None:
    facts = _minimal_facts()
    svc = AiAssistantService(provider=FakeAiProvider(FakeProviderProfile.LOW_CONFIDENCE))
    out = svc.run_turn(
        AiRequestContext(
            source_facts=facts,
            section_ids=(KickoffSectionId.BUDGET_OVERVIEW_SLIDE,),
        )
    )
    assert out.fallback_applied is True
    sec = out.sections[0]
    assert sec.section_confidence <= LOW_SECTION_CONFIDENCE_THRESHOLD
    assert any("TBD" in s.text.upper() for s in sec.suggestions)
    assert any("confirm" in q.lower() for q in sec.questions)


def test_source_facts_never_mutated_by_ai_run() -> None:
    facts = _minimal_facts()
    snapshot = facts.model_dump()
    svc = AiAssistantService(provider=FakeAiProvider(FakeProviderProfile.HALLUCINATING))
    svc.run_turn(
        AiRequestContext(
            source_facts=facts,
            section_ids=tuple(KickoffSectionId),
        )
    )
    assert facts.model_dump() == snapshot


def test_prohibited_entity_invention_is_blocked_or_tbd() -> None:
    facts = _minimal_facts()
    svc = AiAssistantService(provider=FakeAiProvider(FakeProviderProfile.HALLUCINATING))
    out = svc.run_turn(
        AiRequestContext(
            source_facts=facts,
            section_ids=(KickoffSectionId.KEY_RISKS_SLIDE,),
        )
    )
    sec = out.sections[0]
    joined = " ".join(s.text for s in sec.suggestions)
    assert "Sarah" not in joined
    assert "Johnson" not in joined
    assert "PO-99999" not in joined
    assert "ACME" not in joined.upper()


def test_overall_confidence_and_assumption_count_deterministic() -> None:
    facts = _minimal_facts()
    svc = AiAssistantService(provider=FakeAiProvider(FakeProviderProfile.HIGH_CONFIDENCE))
    out = svc.run_turn(
        AiRequestContext(
            source_facts=facts,
            section_ids=(
                KickoffSectionId.TITLE_SLIDE,
                KickoffSectionId.AGENDA_SLIDE,
            ),
        )
    )
    manual = compute_overall_confidence_percent(
        {s.section_id: s.section_confidence for s in out.sections},
        assumption_count_from_sections(out.sections),
    )
    assert out.overall_confidence_percent == manual
    assert out.assumption_count == assumption_count_from_sections(out.sections)


def test_fake_provider_swappable_without_changing_callers() -> None:
    facts = _minimal_facts()
    ctx = AiRequestContext(
        source_facts=facts,
        section_ids=(KickoffSectionId.TITLE_SLIDE,),
    )

    class RecordingProvider:
        def __init__(self) -> None:
            self.calls = 0

        def generate(self, context: AiRequestContext):
            self.calls += 1
            return FakeAiProvider(FakeProviderProfile.HIGH_CONFIDENCE).generate(context)

    rec = RecordingProvider()
    svc = AiAssistantService(provider=rec)
    svc.run_turn(ctx)
    assert rec.calls == 1


def test_source_facts_snapshot_is_deep_copy() -> None:
    facts = _minimal_facts()
    svc = AiAssistantService(provider=FakeAiProvider(FakeProviderProfile.HIGH_CONFIDENCE))
    out = svc.run_turn(
        AiRequestContext(source_facts=facts, section_ids=(KickoffSectionId.TITLE_SLIDE,))
    )
    assert out.source_facts_snapshot is not facts
    assert out.source_facts_snapshot.model_dump() == facts.model_dump()
