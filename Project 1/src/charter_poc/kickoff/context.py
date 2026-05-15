from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from charter_poc.schema.project import GeneratedKickoffSectionContent, SourceFacts
from charter_poc.manifests.kickoff_template_v1 import KickoffSectionId


class KickoffGenerationContext(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_facts: SourceFacts
    confirmed_budget_field_id: str | None = None
    schedule_table_lines: tuple[str, ...] = Field(default_factory=tuple)
    risk_table_lines: tuple[str, ...] = Field(default_factory=tuple)
    cadence_table_lines: tuple[str, ...] = Field(default_factory=tuple)
    next_step_lines: tuple[str, ...] = Field(default_factory=tuple)


class KickoffDeckGenerationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kickoff_sections: dict[KickoffSectionId, GeneratedKickoffSectionContent]
    warnings: list[str] = Field(default_factory=list)
