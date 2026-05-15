from __future__ import annotations

from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import Final


@dataclass(frozen=True)
class CharterSourceCellMapping:
    """One logical charter field read from the official workbook template."""

    field_id: str
    sheet: str
    range_a1: str
    anchor_a1: str


@dataclass(frozen=True)
class TimelineWriteMapping:
    """One write target in the detailed timeline workbook template."""

    field_id: str
    sheet: str
    range_a1: str
    anchor_a1: str


def validate_posix_relative_path(path: str) -> str:
    p = PurePosixPath(path)
    if p.is_absolute() or ".." in p.parts:
        raise ValueError(f"fixture path must be repo-relative posix path, got {path!r}")
    return path


MANIFEST_SPEC_VERSION: Final[str] = "1"
