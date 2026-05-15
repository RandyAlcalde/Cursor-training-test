"""F-11 POC zip, export gate, sessions, safe logging, and API integration."""

from __future__ import annotations

import io
import logging
import zipfile
from pathlib import Path
from typing import Iterable

import pytest
from fastapi.testclient import TestClient

from charter_poc.ai.fake_provider import FakeAiProvider, FakeProviderProfile
from charter_poc.ai.models import AiRequestContext
from charter_poc.ai.service import AiAssistantService
from charter_poc.api.app import app
from charter_poc.manifests.kickoff_template_v1 import KickoffSectionId
from charter_poc.package.export_gate import (
    blocking_review_section_ids,
    can_export_poc_artifacts,
    review_sections_for_export_gate,
)
from charter_poc.package.poc_zip import build_poc_zip_bytes
from charter_poc.package.service import run_poc_export, selected_not_in_zip
from charter_poc.schema.project import SourceFacts
from charter_poc.session.transient import TransientSessionStore
from tests.charter_workbook_helpers import build_charter_with_values
from tests.kickoff_pptx_helpers import build_kickoff_export_template
from tests.timeline_template_helpers import build_detailed_timeline_template_workbook


@pytest.fixture(autouse=True)
def reset_session_store() -> None:
    app.state.session_store = TransientSessionStore(ttl_seconds=3600.0)
    yield


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def _install_templates(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path]:
    tl = tmp_path / "tl.xlsx"
    ko = tmp_path / "ko.pptx"
    build_detailed_timeline_template_workbook(tl)
    build_kickoff_export_template(ko)
    monkeypatch.setenv("CHARTER_POC_TIMELINE_TEMPLATE", str(tl))
    monkeypatch.setenv("CHARTER_POC_KICKOFF_TEMPLATE", str(ko))
    return tl, ko


def _full_approvals(selected: Iterable[str]) -> dict[str, str]:
    return {sid: "approved" for sid in review_sections_for_export_gate(set(selected))}


def test_zip_contains_only_requested_poc_files(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    tl, ko = _install_templates(tmp_path, monkeypatch)
    wd = tmp_path / "work"
    facts = SourceFacts(project_name="Z")
    approvals = _full_approvals({"kickoff-deck", "detailed-timeline"})
    z, _ = run_poc_export(
        work_dir=wd,
        selected_artifact_ids={"kickoff-deck", "detailed-timeline"},
        source_facts=facts,
        section_overrides={},
        timeline_rows=[],
        approvals=approvals,
        metrics={"overall_confidence_percent": 90.0, "assumption_count": 1},
        timeline_template=tl,
        kickoff_template=ko,
    )
    names = zipfile.ZipFile(io.BytesIO(z)).namelist()
    assert set(names) == {"kickoff_deck.pptx", "detailed_timeline.xlsx"}


def test_zip_only_kickoff_when_timeline_not_selected(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    tl, ko = _install_templates(tmp_path, monkeypatch)
    wd = tmp_path / "work2"
    approvals = _full_approvals({"kickoff-deck"})
    z, _ = run_poc_export(
        work_dir=wd,
        selected_artifact_ids={"kickoff-deck"},
        source_facts=SourceFacts(project_name="K"),
        section_overrides={},
        timeline_rows=[],
        approvals=approvals,
        metrics={"overall_confidence_percent": 80.0, "assumption_count": 0},
        timeline_template=tl,
        kickoff_template=ko,
    )
    assert zipfile.ZipFile(io.BytesIO(z)).namelist() == ["kickoff_deck.pptx"]


def test_selected_non_poc_listed_for_results_ui() -> None:
    sel = {"kickoff-deck", "ms-project-export", "funding-allocation-engine"}
    ex = selected_not_in_zip(sel)
    ids = {a for a, _ in ex}
    assert "ms-project-export" in ids
    assert "funding-allocation-engine" in ids
    assert "kickoff-deck" not in ids


def test_export_gate_blocks_until_approved() -> None:
    selected = {"kickoff-deck", "detailed-timeline"}
    approvals = _full_approvals(selected)
    approvals["kickoff_budget"] = "pending"
    assert not can_export_poc_artifacts(selected, approvals)
    blocked = blocking_review_section_ids(selected, approvals)
    assert "kickoff_budget" in blocked


def test_transient_session_destroyed_after_export(client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _install_templates(tmp_path, monkeypatch)
    s = client.post("/api/sessions").json()["session_id"]
    body = _minimal_export_body(s)
    r1 = client.post("/api/export/package", json=body)
    assert r1.status_code == 200
    r2 = client.post("/api/export/package", json=body)
    assert r2.status_code == 404


def test_transient_session_sweep_removes_idle(client: TestClient) -> None:
    store: TransientSessionStore = app.state.session_store
    store._ttl = 0.0  # type: ignore[attr-defined]
    s = client.post("/api/sessions").json()["session_id"]
    assert store.get(s) is not None
    store.sweep_expired()
    assert store.get(s) is None


def test_parse_logs_no_raw_workbook_cell_content(caplog: pytest.LogCaptureFixture, client: TestClient) -> None:
    caplog.set_level(logging.INFO)
    for name in ("charter_poc", "charter_poc.api"):
        logging.getLogger(name).setLevel(logging.INFO)
    secret = "UltraSecretProjectNameXYZ"
    data = build_charter_with_values(project_name=secret)
    client.post(
        "/api/parse-charter",
        files={
            "file": (
                "charter.xlsx",
                data,
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        },
    )
    logged = " ".join(r.getMessage() for r in caplog.records)
    assert secret not in logged
    assert "UltraSecret" not in logged


def test_export_api_returns_headers_and_zip(client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _install_templates(tmp_path, monkeypatch)
    s = client.post("/api/sessions").json()["session_id"]
    body = _minimal_export_body(s)
    body["metrics"] = {"overall_confidence_percent": 77.5, "assumption_count": 4}
    body["selected_artifact_ids"] = ["kickoff-deck", "detailed-timeline", "ms-project-export"]
    res = client.post("/api/export/package", json=body)
    assert res.status_code == 200
    assert res.headers["x-assumption-count"] == "4"
    assert res.headers["x-confidence-percent"] == "77.5"
    assert "kickoff_deck.pptx" in res.headers["x-generated-files"]
    assert "ms-project-export" in res.headers["x-excluded-artifacts"]
    zf = zipfile.ZipFile(io.BytesIO(res.content))
    assert "kickoff_deck.pptx" in zf.namelist()
    assert "detailed_timeline.xlsx" in zf.namelist()


def test_export_api_422_when_not_approved(client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _install_templates(tmp_path, monkeypatch)
    s = client.post("/api/sessions").json()["session_id"]
    body = _minimal_export_body(s)
    body["approvals"]["kickoff_overview"] = "pending"
    res = client.post("/api/export/package", json=body)
    assert res.status_code == 422


def test_e2e_happy_path_parse_then_export(client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _install_templates(tmp_path, monkeypatch)
    raw = build_charter_with_values(project_name="E2E Phoenix")
    pr = client.post(
        "/api/parse-charter",
        files={
            "file": (
                "c.xlsx",
                raw,
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        },
    )
    assert pr.status_code == 200
    facts = pr.json()["source_facts"]
    sid = client.post("/api/sessions").json()["session_id"]
    body = _minimal_export_body(sid, source_facts_override=facts)
    body["timeline_rows"] = [
        {
            "id": "r1",
            "task_description": "M1",
            "duration_display": "1w",
            "start_date": None,
            "end_date": None,
            "comments": "",
            "is_assumption": False,
            "confidence": 50.0,
        }
    ]
    ex = client.post("/api/export/package", json=body)
    assert ex.status_code == 200
    assert ex.headers["x-confidence-percent"] == "88.0"


def test_low_confidence_fake_ai_fallback_still_emits_sections() -> None:
    facts = SourceFacts(project_name="LowPath")
    ctx = AiRequestContext(
        source_facts=facts,
        section_ids=tuple(KickoffSectionId),
    )
    svc = AiAssistantService(FakeAiProvider(FakeProviderProfile.LOW_CONFIDENCE))
    turn = svc.run_turn(ctx)
    assert turn.fallback_applied is True
    assert any(
        "TBD" in (s.text or "") for sec in turn.sections for s in sec.suggestions
    )
    assert len(turn.sections) == len(tuple(KickoffSectionId))


def _minimal_export_body(session_id: str, source_facts_override: dict | None = None) -> dict:
    facts = source_facts_override or SourceFacts(project_name="P").model_dump(mode="json")
    selected = ["kickoff-deck", "detailed-timeline"]
    return {
        "session_id": session_id,
        "selected_artifact_ids": selected,
        "source_facts": facts,
        "section_overrides": {},
        "timeline_rows": [],
        "approvals": _full_approvals(selected),
        "metrics": {"overall_confidence_percent": 88.0, "assumption_count": 2},
    }


def test_poc_zip_skips_missing_paths(tmp_path: Path) -> None:
    p = tmp_path / "a.txt"
    p.write_text("x")
    missing = tmp_path / "gone.txt"
    b = build_poc_zip_bytes({"a.txt": p, "b.txt": missing})
    zf = zipfile.ZipFile(io.BytesIO(b))
    assert zf.namelist() == ["a.txt"]
