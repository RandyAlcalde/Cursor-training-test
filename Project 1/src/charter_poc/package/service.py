"""Orchestrate kickoff + timeline export into a POC zip (F-11)."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from charter_poc.export.kickoff_pptx import export_kickoff_deck_workbook
from charter_poc.export.timeline_xlsx import export_detailed_timeline_workbook
from charter_poc.package.export_gate import blocking_review_section_ids, can_export_poc_artifacts
from charter_poc.package.kickoff_merge import build_kickoff_sections_for_export
from charter_poc.package.poc_zip import build_poc_zip_bytes
from charter_poc.schema.project import SourceFacts, TimelineTemplateWriteValues
from charter_poc.schema.timeline_content import TimelineContentRow

logger = logging.getLogger("charter_poc.package")

POC_ARTIFACT_KICKOFF = "kickoff-deck"
POC_ARTIFACT_TIMELINE = "detailed-timeline"

NON_POC_LABELS: dict[str, str] = {
    "ms-project-export": "MS Project export",
    "funding-allocation-engine": "Funding allocation engine",
    "forecast-hours-workbook": "Forecast hours workbook",
    "comms-workbook": "Comms workbook",
    "raci-workbook": "RACI workbook",
    "purchase-orders-tracker": "Purchase Orders tracker",
}


def repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def default_template_paths() -> tuple[Path, Path]:
    root = repo_root()
    return (
        root / "fixtures/output/detailed_timeline_template.xlsx",
        root / "fixtures/output/kickoff_deck_template.pptx",
    )


def resolve_template_paths() -> tuple[Path, Path]:
    """Allow tests/deploy to override via ``CHARTER_POC_TIMELINE_TEMPLATE`` / ``CHARTER_POC_KICKOFF_TEMPLATE``."""
    import os

    dt, dk = default_template_paths()
    te = os.environ.get("CHARTER_POC_TIMELINE_TEMPLATE")
    ke = os.environ.get("CHARTER_POC_KICKOFF_TEMPLATE")
    return (Path(te) if te else dt, Path(ke) if ke else dk)


def selected_not_in_zip(selected: set[str]) -> list[tuple[str, str]]:
    """Artifacts the user selected that are not packaged (non-POC or not selected for write)."""
    out: list[tuple[str, str]] = []
    for aid in sorted(selected):
        if aid in (POC_ARTIFACT_KICKOFF, POC_ARTIFACT_TIMELINE):
            continue
        label = NON_POC_LABELS.get(aid, aid)
        out.append((aid, label))
    return out


def run_poc_export(
    *,
    work_dir: Path,
    selected_artifact_ids: set[str],
    source_facts: SourceFacts,
    section_overrides: dict[str, str],
    timeline_rows: list[TimelineContentRow],
    approvals: dict[str, str],
    metrics: dict[str, Any],
    timeline_template: Path,
    kickoff_template: Path,
) -> tuple[bytes, dict[str, str]]:
    """
    Returns zip bytes and header key->value for HTTP response (ASCII values).

    Raises:
        ValueError: export gate blocked or template/slide mismatch.
    """
    if not can_export_poc_artifacts(selected_artifact_ids, approvals):
        blocked = blocking_review_section_ids(selected_artifact_ids, approvals)
        raise ValueError(f"export blocked: sections not approved: {blocked}")

    work_dir.mkdir(parents=True, exist_ok=True)
    zip_members: dict[str, Path] = {}

    if POC_ARTIFACT_KICKOFF in selected_artifact_ids:
        if not kickoff_template.is_file():
            raise ValueError(f"kickoff template missing: {kickoff_template}")
        kickoff_sections = build_kickoff_sections_for_export(source_facts, section_overrides)
        out_pptx = work_dir / "kickoff_deck.pptx"
        export_kickoff_deck_workbook(kickoff_template, out_pptx, kickoff_sections)
        zip_members["kickoff_deck.pptx"] = out_pptx
        logger.info(
            "export_kickoff_written",
            extra={"bytes": out_pptx.stat().st_size if out_pptx.is_file() else 0},
        )

    if POC_ARTIFACT_TIMELINE in selected_artifact_ids:
        if not timeline_template.is_file():
            raise ValueError(f"timeline template missing: {timeline_template}")
        header = TimelineTemplateWriteValues(
            project_name=source_facts.project_name,
            funding_display_value=None,
            project_start_date=source_facts.project_start_date,
            project_end_date=source_facts.project_end_date,
        )
        out_xlsx = work_dir / "detailed_timeline.xlsx"
        export_detailed_timeline_workbook(timeline_template, out_xlsx, header, timeline_rows)
        zip_members["detailed_timeline.xlsx"] = out_xlsx
        logger.info(
            "export_timeline_written",
            extra={"bytes": out_xlsx.stat().st_size if out_xlsx.is_file() else 0},
        )

    if not zip_members:
        raise ValueError("no POC outputs selected to package")

    zip_bytes = build_poc_zip_bytes(zip_members)

    generated_names = ",".join(sorted(zip_members.keys()))
    excluded = selected_not_in_zip(selected_artifact_ids)
    excluded_payload = ",".join(aid for aid, _ in excluded)

    headers = {
        "X-Generated-Files": generated_names,
        "X-Excluded-Artifacts": excluded_payload,
        "X-Assumption-Count": str(int(metrics.get("assumption_count", 0))),
        "X-Confidence-Percent": str(float(metrics.get("overall_confidence_percent", 0.0))),
    }
    logger.info(
        "export_zip_built",
        extra={
            "zip_bytes": len(zip_bytes),
            "member_count": len(zip_members),
            "excluded_artifact_count": len(excluded),
        },
    )
    return zip_bytes, headers
