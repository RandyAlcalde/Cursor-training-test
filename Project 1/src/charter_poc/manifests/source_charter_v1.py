from __future__ import annotations

from dataclasses import dataclass
from typing import Final, Tuple

from charter_poc.manifests.types import (
    MANIFEST_SPEC_VERSION,
    CharterSourceCellMapping,
    validate_posix_relative_path,
)

MANIFEST_VERSION: Final[str] = "1.0.0"

_CHARTER_MAPPINGS: Tuple[CharterSourceCellMapping, ...] = (
    CharterSourceCellMapping("project_name", "Sheet1", "B3:D3", "B3"),
    CharterSourceCellMapping("budget_capital_by_fy", "Sheet1", "B6:D6", "B6"),
    CharterSourceCellMapping("budget_expense_by_fy", "Sheet1", "B7:D7", "B7"),
    CharterSourceCellMapping("budget_year0_by_fy", "Sheet1", "B8:D8", "B8"),
    CharterSourceCellMapping("budget_investments_by_fy", "Sheet1", "B9:D9", "B9"),
    CharterSourceCellMapping("project_npv", "Sheet1", "G5", "G5"),
    CharterSourceCellMapping("five_year_rm_impact", "Sheet1", "G6", "G6"),
    CharterSourceCellMapping("irr", "Sheet1", "G7", "G7"),
    CharterSourceCellMapping("payback_years", "Sheet1", "G8", "G8"),
    CharterSourceCellMapping("portfolio", "Sheet1", "B11", "B11"),
    CharterSourceCellMapping("submitted_by", "Sheet1", "D11", "D11"),
    CharterSourceCellMapping("solution_owner", "Sheet1", "F11", "F11"),
    CharterSourceCellMapping("eit_vp", "Sheet1", "H11", "H11"),
    CharterSourceCellMapping("project_start_date", "Sheet1", "B12", "B12"),
    CharterSourceCellMapping("project_end_date", "Sheet1", "D12", "D12"),
    CharterSourceCellMapping("health_indicator", "Sheet1", "F12", "F12"),
    CharterSourceCellMapping("category", "Sheet1", "H12", "H12"),
    CharterSourceCellMapping("out_of_support_date", "Sheet1", "B13", "B13"),
    CharterSourceCellMapping("project_description", "Sheet1", "B16:L16", "B16"),
    CharterSourceCellMapping("risk_of_not_doing", "Sheet1", "B18:L18", "B18"),
)


@dataclass(frozen=True)
class SourceCharterManifestV1:
    """Official Project Charter workbook — read contract (F-01)."""

    manifest_spec_version: str
    manifest_version: str
    workbook_role: str
    fixture_template_path: str
    mappings: Tuple[CharterSourceCellMapping, ...]


SOURCE_CHARTER_MANIFEST_V1 = SourceCharterManifestV1(
    manifest_spec_version=MANIFEST_SPEC_VERSION,
    manifest_version=MANIFEST_VERSION,
    workbook_role="official_charter_template",
    fixture_template_path=validate_posix_relative_path(
        "fixtures/source/official_project_charter_template.xlsx"
    ),
    mappings=_CHARTER_MAPPINGS,
)
