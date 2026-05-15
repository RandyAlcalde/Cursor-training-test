"""Canonical project schema validation."""

from datetime import date

import pytest
from pydantic import ValidationError

from charter_poc.schema.project import (
    ApprovalRecord,
    ApprovalStatus,
    AssumptionRecord,
    ConfidenceMetadata,
    GeneratedKickoffSectionContent,
    GeneratedSections,
    ProjectCanonical,
    SourceFacts,
    TimelineRowSlot,
)


def test_schema_accepts_minimal_valid_project_model() -> None:
    facts = SourceFacts()
    sections = GeneratedSections()
    project = ProjectCanonical(
        source_facts=facts,
        generated_sections=sections,
        assumptions=[],
        confidence=ConfidenceMetadata(overall_percent=0.0, by_section={}),
        approval_by_section={},
    )
    assert project.source_facts is facts
    assert project.confidence.overall_percent == 0.0


def test_schema_rejects_invalid_date_shapes() -> None:
    with pytest.raises(ValidationError) as exc:
        SourceFacts(project_start_date="not-a-date")  # type: ignore[arg-type]
    assert "project_start_date" in str(exc.value).lower() or "date" in str(exc.value).lower()

    with pytest.raises(ValidationError):
        SourceFacts(project_end_date=20250101)  # type: ignore[arg-type]


def test_schema_rejects_invalid_confidence_shapes() -> None:
    with pytest.raises(ValidationError):
        ConfidenceMetadata(overall_percent=-1, by_section={})

    with pytest.raises(ValidationError):
        ConfidenceMetadata(overall_percent=101, by_section={})

    with pytest.raises(ValidationError):
        ConfidenceMetadata(overall_percent=50, by_section={"x": "bad"})  # type: ignore[dict-item]

    # by_section values must be 0-100
    with pytest.raises(ValidationError):
        ConfidenceMetadata(overall_percent=50, by_section={"title_slide": 150.0})


def test_generated_sections_only_use_manifest_section_ids() -> None:
    kickoff = GeneratedKickoffSectionContent(body_markdown="x")
    sections = GeneratedSections(kickoff_sections={"title_slide": kickoff})
    assert sections.kickoff_sections["title_slide"].body_markdown == "x"


def test_timeline_row_slot_model() -> None:
    slot = TimelineRowSlot(row_index=8)
    assert slot.row_index == 8


def test_assumption_and_approval_records() -> None:
    a = AssumptionRecord(
        id="a1",
        statement="Assumed X",
        linked_section_id="title_slide",
    )
    r = ApprovalRecord(status=ApprovalStatus.PENDING)
    assert a.linked_section_id == "title_slide"
    assert r.status == ApprovalStatus.PENDING
