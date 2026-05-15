from __future__ import annotations

from datetime import date

from charter_poc.schema.timeline_content import TimelineContentRow


def clip_row_dates_to_bounds(
    row: TimelineContentRow,
    project_start: date,
    project_end: date,
) -> TimelineContentRow:
    """Ensure start/end (when present) lie within confirmed project boundaries."""
    if row.start_date is None and row.end_date is None:
        return row
    if row.start_date is None or row.end_date is None:
        # Partial dates are treated as uncertain — strip to avoid implying precision.
        extra = " User follow-up: provide both start and end dates within the confirmed project window."
        return row.model_copy(
            update={
                "start_date": None,
                "end_date": None,
                "comments": (row.comments + extra).strip(),
                "is_assumption": True,
                "confidence": min(row.confidence, 40.0),
            }
        )
    s, e = row.start_date, row.end_date
    s = max(s, project_start)
    e = min(e, project_end)
    if s > e:
        return row.model_copy(
            update={
                "start_date": None,
                "end_date": None,
                "comments": (
                    row.comments + " User follow-up: resolve task dates within the project window."
                ).strip(),
                "is_assumption": True,
                "confidence": min(row.confidence, 40.0),
            }
        )
    return row.model_copy(update={"start_date": s, "end_date": e})


def strip_dates_when_bounds_missing(row: TimelineContentRow) -> TimelineContentRow:
    if row.start_date is None and row.end_date is None:
        return row
    return row.model_copy(
        update={
            "start_date": None,
            "end_date": None,
            "comments": (
                row.comments + " Dates held as TBD until project start/end are confirmed."
            ).strip(),
            "is_assumption": True,
            "confidence": min(row.confidence, 40.0),
        }
    )
