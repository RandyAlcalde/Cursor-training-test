"""Charter workbook parser: deterministic ingest + structural validation."""

from __future__ import annotations

import io
import zipfile
from datetime import date
from pathlib import Path

import pytest
from openpyxl import Workbook

from charter_poc.manifests.source_charter_v1 import SOURCE_CHARTER_MANIFEST_V1
from charter_poc.parse.charter_workbook import (
    CharterStructureError,
    parse_official_charter_workbook,
)
from charter_poc.schema.parse_result import FactProvenance
from tests.charter_workbook_helpers import (
    apply_official_merges,
    build_charter_with_values,
    new_official_charter_workbook,
    save_workbook_bytes,
)


def _inject_zip_member(xlsx_bytes: bytes, member: str, data: bytes) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(xlsx_bytes), "r") as zin:
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                if item.filename == member:
                    continue
                zout.writestr(item, zin.read(item.filename))
            zout.writestr(member, data)
    return buf.getvalue()


def test_parses_project_name_from_merged_title_range() -> None:
    data = build_charter_with_values(project_name="Merged Title Alpha")
    result = parse_official_charter_workbook(data)
    assert result.source_facts.project_name == "Merged Title Alpha"
    p = result.provenance["project_name"]
    assert p.anchor_a1 == "B3"
    assert p.range_a1 == "B3:D3"
    assert p.sheet == "Sheet1"
    assert "Merged Title Alpha" in (p.raw_display or "")


def test_parses_date_and_metadata_fields() -> None:
    data = build_charter_with_values(
        project_start=date(2026, 3, 1),
        project_end=date(2026, 9, 30),
        out_of_support=date(2028, 1, 1),
        portfolio="Corp Apps",
        submitted_by="alice",
        solution_owner="bob",
        eit_vp="carol",
        health="Yellow",
        category="Apps",
        npv="42",
    )
    result = parse_official_charter_workbook(data)
    assert result.source_facts.project_start_date == date(2026, 3, 1)
    assert result.source_facts.project_end_date == date(2026, 9, 30)
    assert result.source_facts.out_of_support_date == date(2028, 1, 1)
    assert result.source_facts.portfolio == "Corp Apps"
    assert result.source_facts.submitted_by == "alice"
    assert result.source_facts.solution_owner == "bob"
    assert result.source_facts.eit_vp == "carol"
    assert result.source_facts.health_indicator == "Yellow"
    assert result.source_facts.category == "Apps"
    assert result.source_facts.project_npv == "42"
    assert "project_start_date" in result.provenance
    assert result.provenance["project_start_date"].coerced_date == date(2026, 3, 1)


def test_parses_long_form_text_from_merged_answer_ranges() -> None:
    long_desc = "Paragraph one.\n\nParagraph two with enough text."
    long_risk = "Risk A; Risk B."
    data = build_charter_with_values(project_description=long_desc, risk_of_not_doing=long_risk)
    result = parse_official_charter_workbook(data)
    assert result.source_facts.project_description == long_desc
    assert result.source_facts.risk_of_not_doing == long_risk
    assert result.provenance["project_description"].range_a1 == "B16:L16"
    assert result.provenance["risk_of_not_doing"].anchor_a1 == "B18"


def test_accepts_structurally_valid_workbook_with_blank_business_cells() -> None:
    wb, ws = new_official_charter_workbook()
    apply_official_merges(ws)
    data = save_workbook_bytes(wb)
    result = parse_official_charter_workbook(data)
    assert result.source_facts.project_name is None
    assert len(result.missing_field_ids) == len(SOURCE_CHARTER_MANIFEST_V1.mappings)
    assert not result.warnings


def test_rejects_workbook_missing_sheet1() -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Other"
    apply_official_merges(ws)
    data = save_workbook_bytes(wb)
    with pytest.raises(CharterStructureError, match="Sheet1"):
        parse_official_charter_workbook(data)


def test_rejects_workbook_with_wrong_title_merge_shape() -> None:
    wb, ws = new_official_charter_workbook()
    ws.merge_cells("B3:C3")  # manifest requires B3:D3
    ws["B3"] = "Bad merge"
    data = save_workbook_bytes(wb)
    with pytest.raises(CharterStructureError, match="project_name|merge|B3:D3"):
        parse_official_charter_workbook(data)


def test_rejects_workbook_with_vba_project() -> None:
    data = build_charter_with_values()
    poisoned = _inject_zip_member(data, "xl/vbaProject.bin", b"FAKE")
    with pytest.raises(CharterStructureError, match="(?i)macro|vba"):
        parse_official_charter_workbook(poisoned)


def test_rejects_workbook_with_external_link_parts() -> None:
    data = build_charter_with_values()
    poisoned = _inject_zip_member(
        data,
        "xl/externalLinks/externalLink1.xml",
        b'<?xml version="1.0"?><externalLink xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"/>',
    )
    with pytest.raises(CharterStructureError, match="external"):
        parse_official_charter_workbook(poisoned)


def test_provenance_stored_for_extracted_values() -> None:
    data = build_charter_with_values(project_name="Prov Test")
    result = parse_official_charter_workbook(data)
    for m in SOURCE_CHARTER_MANIFEST_V1.mappings:
        assert m.field_id in result.provenance
        prov = result.provenance[m.field_id]
        assert isinstance(prov, FactProvenance)
        assert prov.field_id == m.field_id
        assert prov.sheet == m.sheet
        assert prov.range_a1 == m.range_a1
        assert prov.anchor_a1 == m.anchor_a1


def test_fixture_official_template_parses_structurally() -> None:
    root = Path(__file__).resolve().parents[1]
    path = root / SOURCE_CHARTER_MANIFEST_V1.fixture_template_path
    if not path.is_file():
        pytest.skip("fixture missing; run scripts/bootstrap_fixtures.ps1")
    parse_official_charter_workbook(path)


def test_date_parse_warning_and_missing_when_unparseable_string() -> None:
    wb, ws = new_official_charter_workbook()
    apply_official_merges(ws)
    ws["B12"] = "not-a-real-date"
    data = save_workbook_bytes(wb)
    result = parse_official_charter_workbook(data)
    assert result.source_facts.project_start_date is None
    assert "project_start_date" in result.missing_field_ids
    assert any("project_start_date" in w for w in result.warnings)
