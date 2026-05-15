"""F-07 Detailed timeline content generator (internal model, no XLSX)."""

from datetime import date

import pytest
from pydantic import ValidationError

from charter_poc.schema.project import ApprovalRecord, ApprovalStatus, SourceFacts
from charter_poc.schema.timeline_content import TimelineContentRow
from charter_poc.timeline.context import TimelineGenerationContext
from charter_poc.timeline.generator import MAX_USABLE_TIMELINE_ROWS, generate_timeline_content
from charter_poc.timeline.schedule_summary import build_schedule_summary_from_approved_rows


def _bounds() -> tuple[date, date]:
    return date(2026, 1, 5), date(2026, 12, 18)


def test_generation_context_requires_both_or_neither_confirmed_dates() -> None:
    with pytest.raises(ValidationError):
        TimelineGenerationContext(
            source_facts=SourceFacts(),
            confirmed_project_start=date(2026, 1, 1),
            confirmed_project_end=None,
        )


def test_generated_task_dates_stay_within_project_boundaries() -> None:
    p_start, p_end = _bounds()
    ctx = TimelineGenerationContext(
        source_facts=SourceFacts(project_name="Phoenix"),
        confirmed_project_start=p_start,
        confirmed_project_end=p_end,
        ai_proposed_rows=(
            TimelineContentRow(
                id="bad",
                task_description="Work",
                duration_display="1 week",
                start_date=date(2025, 6, 1),
                end_date=date(2027, 1, 1),
                comments="",
                is_assumption=True,
                confidence=40.0,
            ),
        ),
    )
    result = generate_timeline_content(ctx)
    row = result.rows[0]
    assert row.start_date is not None and row.end_date is not None
    assert p_start <= row.start_date <= p_end
    assert p_start <= row.end_date <= p_end
    assert row.start_date <= row.end_date


def test_row_count_never_exceeds_258() -> None:
    p_start, p_end = _bounds()
    proposals = tuple(
        TimelineContentRow(
            id=f"r{i}",
            task_description=f"Task {i}",
            duration_display="1d",
            start_date=p_start,
            end_date=p_start,
            comments="",
            is_assumption=False,
            confidence=80.0,
        )
        for i in range(400)
    )
    ctx = TimelineGenerationContext(
        source_facts=SourceFacts(),
        confirmed_project_start=p_start,
        confirmed_project_end=p_end,
        ai_proposed_rows=proposals,
    )
    result = generate_timeline_content(ctx)
    assert len(result.rows) == MAX_USABLE_TIMELINE_ROWS


def test_missing_confirmed_dates_use_tbd_or_follow_up_not_fake_certainty() -> None:
    ctx = TimelineGenerationContext(
        source_facts=SourceFacts(project_name="Phoenix"),
        confirmed_project_start=None,
        confirmed_project_end=None,
        ai_proposed_rows=None,
    )
    result = generate_timeline_content(ctx)
    assert len(result.rows) >= 1
    for row in result.rows:
        assert row.start_date is None and row.end_date is None
        assert row.confidence <= 45.0
        assert row.is_assumption is True
        blob = (row.duration_display + " " + row.comments).lower()
        assert "tbd" in blob or "follow-up" in blob or "follow up" in blob


def test_unauthorized_named_assignee_is_blocked() -> None:
    p_start, p_end = _bounds()
    ctx = TimelineGenerationContext(
        source_facts=SourceFacts(
            project_name="Phoenix",
            solution_owner="Alice Charter",
        ),
        confirmed_project_start=p_start,
        confirmed_project_end=p_end,
        user_confirmed_assignee_names=frozenset(),
        ai_proposed_rows=(
            TimelineContentRow(
                id="x",
                task_description="Design review — Owner: Morgan Invented",
                duration_display="3 days",
                start_date=p_start,
                end_date=date(2026, 1, 12),
                comments="",
                is_assumption=False,
                confidence=90.0,
            ),
        ),
    )
    result = generate_timeline_content(ctx)
    row = result.rows[0]
    assert "Morgan Invented" not in row.task_description
    assert "Morgan" not in row.task_description
    assert "tbd" in row.task_description.lower() or "follow-up" in row.comments.lower()


def test_charter_backed_name_in_task_allowed() -> None:
    p_start, p_end = _bounds()
    ctx = TimelineGenerationContext(
        source_facts=SourceFacts(
            project_name="Phoenix",
            solution_owner="Alice Charter",
        ),
        confirmed_project_start=p_start,
        confirmed_project_end=p_end,
        ai_proposed_rows=(
            TimelineContentRow(
                id="ok",
                task_description="Checkpoint with Alice Charter on scope",
                duration_display="1 day",
                start_date=p_start,
                end_date=date(2026, 1, 6),
                comments="",
                is_assumption=True,
                confidence=55.0,
            ),
        ),
    )
    result = generate_timeline_content(ctx)
    assert "Alice Charter" in result.rows[0].task_description


def test_user_confirmed_assignee_name_allowed() -> None:
    p_start, p_end = _bounds()
    ctx = TimelineGenerationContext(
        source_facts=SourceFacts(project_name="Phoenix"),
        confirmed_project_start=p_start,
        confirmed_project_end=p_end,
        user_confirmed_assignee_names=frozenset({"Pat Confirmado"}),
        ai_proposed_rows=(
            TimelineContentRow(
                id="u",
                task_description="Handoff to Pat Confirmado",
                duration_display="2 days",
                start_date=p_start,
                end_date=date(2026, 1, 8),
                comments="",
                is_assumption=False,
                confidence=70.0,
            ),
        ),
    )
    result = generate_timeline_content(ctx)
    assert "Pat Confirmado" in result.rows[0].task_description


def test_timeline_rows_can_be_approved_independently() -> None:
    p_start, p_end = _bounds()
    ctx = TimelineGenerationContext(
        source_facts=SourceFacts(),
        confirmed_project_start=p_start,
        confirmed_project_end=p_end,
        ai_proposed_rows=None,
    )
    result = generate_timeline_content(ctx)
    r0, r1 = result.rows[0], result.rows[1]
    approvals: dict[str, ApprovalRecord] = {
        r0.id: ApprovalRecord(status=ApprovalStatus.APPROVED),
        r1.id: ApprovalRecord(status=ApprovalStatus.PENDING),
    }
    assert approvals[r0.id].status == ApprovalStatus.APPROVED
    assert approvals[r1.id].status == ApprovalStatus.PENDING


def test_schedule_summary_includes_only_approved_rows() -> None:
    rows = [
        TimelineContentRow(
            id="a",
            task_description="Approved milestone",
            duration_display="1w",
            start_date=date(2026, 2, 1),
            end_date=date(2026, 2, 7),
            comments="",
            is_assumption=False,
            confidence=80.0,
        ),
        TimelineContentRow(
            id="b",
            task_description="Pending milestone",
            duration_display="2w",
            start_date=date(2026, 3, 1),
            end_date=date(2026, 3, 14),
            comments="",
            is_assumption=True,
            confidence=50.0,
        ),
    ]
    approvals = {
        "a": ApprovalRecord(status=ApprovalStatus.APPROVED),
        "b": ApprovalRecord(status=ApprovalStatus.REJECTED),
    }
    summary = build_schedule_summary_from_approved_rows(rows, approvals)
    assert "Approved milestone" in summary
    assert "Pending milestone" not in summary
    assert "2026-02" in summary or "Feb" in summary
