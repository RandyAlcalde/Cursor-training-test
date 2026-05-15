"""Minimal /lite UI (no Node build)."""

from fastapi.testclient import TestClient

from charter_poc.api.app import app


def test_lite_ui_returns_html() -> None:
    r = TestClient(app).get("/lite")
    assert r.status_code == 200
    assert "text/html" in r.headers.get("content-type", "")
    assert "/api/parse-charter" in r.text
    assert "/api/sessions" in r.text
