"""Static mock UI (no JS / no API from the page itself)."""

from fastapi.testclient import TestClient

from charter_poc.api.app import app


def test_ui_path_returns_ui_preview_file() -> None:
    r = TestClient(app).get("/ui")
    assert r.status_code == 200
    assert "Charter POC" in r.text
    assert "/api/sessions" in r.text
    assert "Continue to parse preview" in r.text
    assert "Review workspace" in r.text
    assert "Export results" in r.text
