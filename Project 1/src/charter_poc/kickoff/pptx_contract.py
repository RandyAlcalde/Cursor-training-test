"""Shape names and table geometry expected by `export_kickoff_deck_workbook` (F-10).

Official fixtures should expose the same hooks; tests build minimal templates using these names.
"""

from __future__ import annotations

from typing import Final

NAME_SCHEDULE_TABLE: Final[str] = "EXPORT_SCHEDULE_TABLE"
NAME_RISKS_TABLE: Final[str] = "EXPORT_RISKS_TABLE"
NAME_CADENCES_TABLE: Final[str] = "EXPORT_CADENCES_TABLE"

# First data row index below header row in template tables (python-pptx is 0-based).
TABLE_HEADER_ROW: Final[int] = 0
TABLE_FIRST_DATA_ROW: Final[int] = 1
TABLE_MAX_DATA_ROWS: Final[int] = 9
