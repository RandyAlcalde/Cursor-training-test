from __future__ import annotations

from typing import Final

# Kickoff deck tables (schedule, risks, cadences) — POC cap before PPTX export (F-08).
DECK_TABLE_MAX_ROWS: Final[int] = 9

BUDGET_FACT_FIELD_IDS: Final[tuple[str, ...]] = (
    "budget_capital_by_fy",
    "budget_expense_by_fy",
    "budget_year0_by_fy",
    "budget_investments_by_fy",
)
