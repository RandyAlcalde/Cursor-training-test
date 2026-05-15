from __future__ import annotations

import uuid
from datetime import date, timedelta

from charter_poc.schema.project import SourceFacts
from charter_poc.schema.timeline_content import MAX_USABLE_TIMELINE_ROWS, TimelineContentRow
from charter_poc.timeline.context import TimelineGenerationContext, TimelineGenerationResult
from charter_poc.timeline.name_policy import sanitize_task_assignee_policy
from charter_poc.timeline.validation import clip_row_dates_to_bounds, strip_dates_when_bounds_missing

__all__ = ["generate_timeline_content", "MAX_USABLE_TIMELINE_ROWS"]


def _span_days(p_start: date, p_end: date) -> int:
    return (p_end - p_start).days + 1


def _default_rows_with_bounds(facts: SourceFacts, p_start: date, p_end: date) -> list[TimelineContentRow]:
    name = facts.project_name or "TBD project"
    total = max(_span_days(p_start, p_end), 1)
    third = max(total // 3, 1)
    m1_end = min(p_start + timedelta(days=min(third, _span_days(p_start, p_end) - 1)), p_end)
    m2_start = min(p_start + timedelta(days=third), p_end)
    m2_end = min(m2_start + timedelta(days=min(third, (p_end - m2_start).days)), p_end)
    m3_start = max(p_end - timedelta(days=min(third, (p_end - p_start).days)), p_start)

    return [
        TimelineContentRow(
            id=str(uuid.uuid4()),
            task_description=f"Initiation & alignment — {name}",
            duration_display=f"{(m1_end - p_start).days + 1} calendar days",
            start_date=p_start,
            end_date=m1_end,
            comments="Internal milestone; refine with charter stakeholders.",
            is_assumption=True,
            confidence=55.0,
        ),
        TimelineContentRow(
            id=str(uuid.uuid4()),
            task_description=f"Core delivery tranche — {name}",
            duration_display=f"{(m2_end - m2_start).days + 1} calendar days",
            start_date=m2_start,
            end_date=m2_end,
            comments="Internal milestone; adjust phasing when scope is locked.",
            is_assumption=True,
            confidence=50.0,
        ),
        TimelineContentRow(
            id=str(uuid.uuid4()),
            task_description=f"Transition & closeout readiness — {name}",
            duration_display=f"{(p_end - m3_start).days + 1} calendar days",
            start_date=m3_start,
            end_date=p_end,
            comments="Internal milestone; exit criteria TBD until governance confirms.",
            is_assumption=True,
            confidence=48.0,
        ),
    ]


def _default_rows_without_bounds(facts: SourceFacts) -> list[TimelineContentRow]:
    name = facts.project_name or "TBD project"
    return [
        TimelineContentRow(
            id=str(uuid.uuid4()),
            task_description=f"High-level schedule — {name}",
            duration_display="TBD",
            start_date=None,
            end_date=None,
            comments="User follow-up: confirm project start and end dates before scheduling tasks.",
            is_assumption=True,
            confidence=30.0,
        ),
    ]


def _post_process_row(
    row: TimelineContentRow,
    *,
    facts: SourceFacts,
    user_names: frozenset[str],
    bounds: tuple[date, date] | None,
) -> TimelineContentRow:
    desc, extra_comment = sanitize_task_assignee_policy(
        row.task_description, facts=facts, user_confirmed_assignee_names=user_names
    )
    comments = row.comments
    if extra_comment:
        comments = f"{comments} {extra_comment}".strip() if comments else extra_comment
    row = row.model_copy(update={"task_description": desc, "comments": comments})
    if bounds is None:
        return strip_dates_when_bounds_missing(row)
    return clip_row_dates_to_bounds(row, bounds[0], bounds[1])


def generate_timeline_content(ctx: TimelineGenerationContext) -> TimelineGenerationResult:
    """Build internal timeline rows (no Excel). Respects caps, bounds, and name policy."""
    bounds: tuple[date, date] | None = None
    if ctx.confirmed_project_start is not None and ctx.confirmed_project_end is not None:
        bounds = (ctx.confirmed_project_start, ctx.confirmed_project_end)

    if ctx.ai_proposed_rows is not None:
        base = list(ctx.ai_proposed_rows)
    elif bounds is not None:
        base = _default_rows_with_bounds(ctx.source_facts, bounds[0], bounds[1])
    else:
        base = _default_rows_without_bounds(ctx.source_facts)

    warnings: list[str] = []
    if len(base) > MAX_USABLE_TIMELINE_ROWS:
        warnings.append(
            f"Truncated timeline from {len(base)} rows to {MAX_USABLE_TIMELINE_ROWS} (template limit)."
        )
        base = base[:MAX_USABLE_TIMELINE_ROWS]

    processed = [
        _post_process_row(
            row,
            facts=ctx.source_facts,
            user_names=ctx.user_confirmed_assignee_names,
            bounds=bounds,
        )
        for row in base
    ]

    return TimelineGenerationResult(rows=processed, truncation_warnings=warnings)
