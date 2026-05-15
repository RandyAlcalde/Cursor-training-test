from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from charter_poc.manifests.kickoff_template_v1 import KickoffSectionId
from charter_poc.schema.project import SourceFacts


class SuggestionItem(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    text: str
    is_assumption: bool


class SectionAiOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    section_id: str
    questions: list[str] = Field(default_factory=list)
    suggestions: list[SuggestionItem] = Field(default_factory=list)
    section_confidence: float = Field(ge=0.0, le=100.0)


class AiRequestContext(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_facts: SourceFacts
    section_ids: tuple[KickoffSectionId, ...]


class AiTurnOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_facts_snapshot: SourceFacts
    sections: list[SectionAiOutput]
    overall_confidence_percent: float = Field(ge=0.0, le=100.0)
    assumption_count: int = Field(ge=0)
    fallback_applied: bool = False
