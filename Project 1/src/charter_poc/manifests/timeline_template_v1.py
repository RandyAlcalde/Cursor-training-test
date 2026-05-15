from __future__ import annotations

from dataclasses import dataclass
from typing import Final, Tuple

from charter_poc.manifests.types import (
    MANIFEST_SPEC_VERSION,
    TimelineWriteMapping,
    validate_posix_relative_path,
)

MANIFEST_VERSION: Final[str] = "1.0.0"

_TIMELINE_WRITE_MAPPINGS: Tuple[TimelineWriteMapping, ...] = (
    TimelineWriteMapping("project_name", "Sheet1", "C2:E2", "C2"),
    TimelineWriteMapping("funding_display_value", "Sheet1", "C3:E3", "C3"),
    TimelineWriteMapping("project_start_date", "Sheet1", "C4:E4", "C4"),
    TimelineWriteMapping("project_end_date", "Sheet1", "C5:E5", "C5"),
    TimelineWriteMapping("timeline_rows", "Sheet1", "B8:F265", "B8"),
)


@dataclass(frozen=True)
class DetailedTimelineTemplateManifestV1:
    """Detailed timeline workbook template — write contract (F-01)."""

    manifest_spec_version: str
    manifest_version: str
    template_role: str
    fixture_template_path: str
    write_mappings: Tuple[TimelineWriteMapping, ...]


DETAILED_TIMELINE_TEMPLATE_MANIFEST_V1 = DetailedTimelineTemplateManifestV1(
    manifest_spec_version=MANIFEST_SPEC_VERSION,
    manifest_version=MANIFEST_VERSION,
    template_role="detailed_timeline_workbook",
    fixture_template_path=validate_posix_relative_path(
        "fixtures/output/detailed_timeline_template.xlsx"
    ),
    write_mappings=_TIMELINE_WRITE_MAPPINGS,
)
