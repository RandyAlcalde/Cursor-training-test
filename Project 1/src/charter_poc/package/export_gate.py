"""Mirror frontend export gate: POC artifacts require approved review sections (F-11)."""

from __future__ import annotations

from typing import Final

# Must stay aligned with frontend `reviewSections.ts`.
ReviewSectionId = str

_REVIEW_ROWS: Final[tuple[tuple[ReviewSectionId, str], ...]] = (
    ("kickoff_overview", "kickoff"),
    ("kickoff_schedule", "kickoff"),
    ("kickoff_budget", "kickoff"),
    ("kickoff_risks", "kickoff"),
    ("kickoff_org", "kickoff"),
    ("kickoff_cadences", "kickoff"),
    ("kickoff_next_steps", "kickoff"),
    ("timeline_rows", "timeline"),
    ("timeline_assumptions", "timeline"),
)

_POC_ARTIFACT_BY_KIND: Final[dict[str, str]] = {
    "kickoff": "kickoff-deck",
    "timeline": "detailed-timeline",
}


def review_sections_for_export_gate(selected_artifact_ids: set[str]) -> list[ReviewSectionId]:
    out: list[ReviewSectionId] = []
    for sid, kind in _REVIEW_ROWS:
        poc_id = _POC_ARTIFACT_BY_KIND[kind]
        if poc_id in selected_artifact_ids:
            out.append(sid)
    return out


def blocking_review_section_ids(
    selected_artifact_ids: set[str],
    approvals: dict[ReviewSectionId, str],
) -> list[ReviewSectionId]:
    """Sections that still block POC export for the current selection."""
    blocked: list[ReviewSectionId] = []
    for sid in review_sections_for_export_gate(selected_artifact_ids):
        if approvals.get(sid) != "approved":
            blocked.append(sid)
    return blocked


def can_export_poc_artifacts(
    selected_artifact_ids: set[str],
    approvals: dict[ReviewSectionId, str],
) -> bool:
    return len(blocking_review_section_ids(selected_artifact_ids, approvals)) == 0
