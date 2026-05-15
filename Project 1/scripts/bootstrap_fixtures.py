#!/usr/bin/env python3
"""Generate fixtures under fixtures/ for local dev and tests (official charter + export templates)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Test helpers reuse charter_poc; src must precede tests on sys.path.
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]

from charter_workbook_helpers import build_charter_with_values
from kickoff_pptx_helpers import build_kickoff_export_template
from timeline_template_helpers import build_detailed_timeline_template_workbook


def main() -> None:
    source = ROOT / "fixtures/source"
    output = ROOT / "fixtures/output"
    source.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)

    charter_path = source / "official_project_charter_template.xlsx"
    charter_path.write_bytes(build_charter_with_values())
    print(f"Wrote {charter_path.relative_to(ROOT)}")

    tl_path = output / "detailed_timeline_template.xlsx"
    build_detailed_timeline_template_workbook(tl_path)
    print(f"Wrote {tl_path.relative_to(ROOT)}")

    ko_path = output / "kickoff_deck_template.pptx"
    build_kickoff_export_template(ko_path)
    print(f"Wrote {ko_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
