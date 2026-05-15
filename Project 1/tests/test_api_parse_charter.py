"""FastAPI charter parse endpoint."""

from fastapi.testclient import TestClient

from charter_poc.api.app import app
from tests.charter_workbook_helpers import build_charter_with_values

client = TestClient(app)


def test_parse_charter_returns_extracted_facts() -> None:
    data = build_charter_with_values(project_name="API Charter")
    res = client.post(
        "/api/parse-charter",
        files={
            "file": (
                "charter.xlsx",
                data,
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["source_facts"]["project_name"] == "API Charter"
    assert isinstance(body["missing_field_ids"], list)
    assert isinstance(body["warnings"], list)


def test_parse_charter_rejects_non_xlsx_name() -> None:
    res = client.post(
        "/api/parse-charter",
        files={"file": ("bad.pdf", b"%PDF", "application/pdf")},
    )
    assert res.status_code == 400
