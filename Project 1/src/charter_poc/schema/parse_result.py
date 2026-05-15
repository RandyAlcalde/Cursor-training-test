from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict

from charter_poc.schema.project import SourceFacts


ExcelValueKind = Literal["empty", "string", "number", "date", "bool", "other"]


class FactProvenance(BaseModel):
    """Where a charter field was read from (anchor / range per manifest)."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    field_id: str
    sheet: str
    range_a1: str
    anchor_a1: str
    raw_display: str | None
    excel_value_kind: ExcelValueKind
    coerced_date: date | None = None


class CharterParseResult(BaseModel):
    """Deterministic charter ingest outcome (no AI)."""

    model_config = ConfigDict(extra="forbid")

    source_facts: SourceFacts
    missing_field_ids: list[str]
    warnings: list[str]
    provenance: dict[str, FactProvenance]


class CharterStructureError(ValueError):
    """Workbook package or on-sheet layout does not match the official charter contract."""


# Re-export name for `from charter_poc.schema import CharterStructureError`
__all__ = [
    "CharterParseResult",
    "CharterStructureError",
    "ExcelValueKind",
    "FactProvenance",
]
