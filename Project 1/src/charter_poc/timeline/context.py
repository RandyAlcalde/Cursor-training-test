from __future__ import annotations

from datetime import date

from pydantic import BaseModel, ConfigDict, Field, model_validator

from charter_poc.schema.project import SourceFacts
from charter_poc.schema.timeline_content import TimelineContentRow


class TimelineGenerationContext(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_facts: SourceFacts
    confirmed_project_start: date | None = None
    confirmed_project_end: date | None = None
    user_confirmed_assignee_names: frozenset[str] = frozenset()
    ai_proposed_rows: tuple[TimelineContentRow, ...] | None = None

    @model_validator(mode="after")
    def _dates_both_or_neither(self) -> TimelineGenerationContext:
        a, b = self.confirmed_project_start, self.confirmed_project_end
        if (a is None) ^ (b is None):
            raise ValueError(
                "confirmed_project_start and confirmed_project_end must both be set or both omitted"
            )
        if a is not None and b is not None and a > b:
            raise ValueError("confirmed_project_start must be on or before confirmed_project_end")
        return self


class TimelineGenerationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rows: list[TimelineContentRow]
    truncation_warnings: list[str] = Field(default_factory=list)
