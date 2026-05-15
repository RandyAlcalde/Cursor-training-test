from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from charter_poc.schema.project import SourceFacts
from charter_poc.schema.timeline_content import TimelineContentRow


class ExportMetrics(BaseModel):
    model_config = ConfigDict(extra="forbid")

    overall_confidence_percent: float = Field(ge=0.0, le=100.0)
    assumption_count: int = Field(ge=0)


class ExportPackageRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    session_id: str = Field(min_length=8)
    selected_artifact_ids: list[str]
    source_facts: SourceFacts
    section_overrides: dict[str, str] = Field(default_factory=dict)
    timeline_rows: list[TimelineContentRow] = Field(default_factory=list)
    approvals: dict[str, str]
    metrics: ExportMetrics
