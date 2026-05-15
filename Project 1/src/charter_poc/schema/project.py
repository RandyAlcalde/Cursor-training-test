from __future__ import annotations

from datetime import date
from enum import StrEnum
from pydantic import BaseModel, ConfigDict, Field, field_validator

from charter_poc.manifests.kickoff_template_v1 import KickoffSectionId
from charter_poc.schema.timeline_content import DetailedTimelineContent


class ApprovalStatus(StrEnum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class ApprovalRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: ApprovalStatus = ApprovalStatus.PENDING
    reviewer_note: str | None = None


class AssumptionRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    statement: str
    linked_section_id: KickoffSectionId | None = None


class ConfidenceMetadata(BaseModel):
    model_config = ConfigDict(extra="forbid")

    overall_percent: float = Field(ge=0.0, le=100.0)
    by_section: dict[str, float] = Field(default_factory=dict)

    @field_validator("by_section")
    @classmethod
    def _scores_in_range(cls, v: dict[str, float]) -> dict[str, float]:
        for key, val in v.items():
            if not isinstance(val, (int, float)):
                raise ValueError(f"confidence for {key!r} must be numeric")
            f = float(val)
            if f < 0 or f > 100:
                raise ValueError(f"confidence for {key!r} must be between 0 and 100")
        return {k: float(v[k]) for k in v}


class GeneratedKickoffSectionContent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    body_markdown: str = ""


class TimelineRowSlot(BaseModel):
    """One logical timeline row in B:F (row index within template band)."""

    model_config = ConfigDict(extra="forbid")

    row_index: int = Field(ge=8, le=265)


class TimelineTemplateWriteValues(BaseModel):
    model_config = ConfigDict(extra="forbid")

    project_name: str | None = None
    funding_display_value: str | None = None
    project_start_date: date | None = None
    project_end_date: date | None = None
    timeline_rows: list[TimelineRowSlot] = Field(default_factory=list)


class GeneratedSections(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kickoff_sections: dict[KickoffSectionId, GeneratedKickoffSectionContent] = Field(
        default_factory=dict
    )
    timeline: TimelineTemplateWriteValues = Field(default_factory=TimelineTemplateWriteValues)
    detailed_timeline: DetailedTimelineContent | None = None


class SourceFacts(BaseModel):
    """Exact charter fields as read from the official template (values optional until parsed)."""

    model_config = ConfigDict(extra="forbid")

    project_name: str | None = None
    budget_capital_by_fy: str | None = None
    budget_expense_by_fy: str | None = None
    budget_year0_by_fy: str | None = None
    budget_investments_by_fy: str | None = None
    project_npv: str | None = None
    five_year_rm_impact: str | None = None
    irr: str | None = None
    payback_years: str | None = None
    portfolio: str | None = None
    submitted_by: str | None = None
    solution_owner: str | None = None
    eit_vp: str | None = None
    project_start_date: date | None = None
    project_end_date: date | None = None
    health_indicator: str | None = None
    category: str | None = None
    out_of_support_date: date | None = None
    project_description: str | None = None
    risk_of_not_doing: str | None = None


class ProjectCanonical(BaseModel):
    """Single in-memory contract for charter → generated artifacts (F-01)."""

    model_config = ConfigDict(extra="forbid")

    source_facts: SourceFacts
    generated_sections: GeneratedSections
    assumptions: list[AssumptionRecord] = Field(default_factory=list)
    confidence: ConfidenceMetadata
    approval_by_section: dict[KickoffSectionId, ApprovalRecord] = Field(default_factory=dict)
