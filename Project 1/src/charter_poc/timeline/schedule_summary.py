from __future__ import annotations

from charter_poc.schema.project import ApprovalRecord, ApprovalStatus
from charter_poc.schema.timeline_content import TimelineContentRow


def build_schedule_summary_from_approved_rows(
    rows: list[TimelineContentRow],
    approval_by_row_id: dict[str, ApprovalRecord],
) -> str:
    """Derive high-level schedule text from rows the reviewer approved (F-07)."""
    lines: list[str] = []
    for row in rows:
        rec = approval_by_row_id.get(row.id)
        if rec is None or rec.status != ApprovalStatus.APPROVED:
            continue
        window = "dates TBD"
        if row.start_date is not None and row.end_date is not None:
            window = f"{row.start_date.isoformat()} → {row.end_date.isoformat()}"
        elif row.start_date is not None:
            window = f"from {row.start_date.isoformat()} (end TBD)"
        lines.append(f"- {row.task_description} ({window}; {row.duration_display})")
    return "\n".join(lines) if lines else ""
