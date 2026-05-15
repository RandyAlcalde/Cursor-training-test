from __future__ import annotations

from datetime import date
from typing import Final

from pydantic import BaseModel, ConfigDict, Field, field_validator

# Matches detailed timeline template band B8:F265 (258 usable rows).
MAX_USABLE_TIMELINE_ROWS: Final[int] = 258


class TimelineContentRow(BaseModel):
    """Internal detailed-timeline row before Excel export (F-07)."""

    model_config = ConfigDict(extra="forbid")

    id: str
    task_description: str
    duration_display: str
    start_date: date | None = None
    end_date: date | None = None
    comments: str = ""
    is_assumption: bool = False
    confidence: float = Field(ge=0.0, le=100.0)


class DetailedTimelineContent(BaseModel):
    """Approved-ready timeline content; row-level approvals live in session state."""

    model_config = ConfigDict(extra="forbid")

    rows: list[TimelineContentRow] = Field(default_factory=list)

    @field_validator("rows")
    @classmethod
    def _cap_rows(cls, v: list[TimelineContentRow]) -> list[TimelineContentRow]:
        if len(v) > MAX_USABLE_TIMELINE_ROWS:
            raise ValueError(f"at most {MAX_USABLE_TIMELINE_ROWS} timeline rows allowed")
        return v
