from __future__ import annotations

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import BackgroundTasks, Depends, FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles

from charter_poc.api.export_models import ExportPackageRequest
from charter_poc.api.lite_ui import LITE_UI_HTML
from charter_poc.api.mock_ui import load_mock_ui_html
from charter_poc.logging_utils import log_charter_upload_parsed
from charter_poc.package.service import resolve_template_paths, run_poc_export
from charter_poc.parse.charter_workbook import parse_official_charter_workbook
from charter_poc.schema.parse_result import CharterStructureError
from charter_poc.session.transient import TransientSessionStore

_EXPOSE_HEADERS = (
    "X-Generated-Files",
    "X-Excluded-Artifacts",
    "X-Assumption-Count",
    "X-Confidence-Percent",
)

_REPO_ROOT = Path(__file__).resolve().parents[3]
_FRONTEND_DIST = _REPO_ROOT / "frontend" / "dist"


def _cors_settings() -> tuple[list[str], bool]:
    """Explicit origins + credentials, or wildcard without credentials (never both — AC-07)."""
    raw = os.environ.get("CHARTER_POC_CORS_ORIGINS", "").strip()
    if not raw or raw == "*":
        return (["*"], False)
    origins = [o.strip() for o in raw.split(",") if o.strip()]
    creds = os.environ.get("CHARTER_POC_CORS_CREDENTIALS", "true").lower() in ("1", "true", "yes")
    return (origins, creds)


def _spa_index_path() -> Path:
    return _FRONTEND_DIST / "index.html"


def _spa_ready() -> bool:
    return _spa_index_path().is_file()


@asynccontextmanager
async def lifespan(app: FastAPI):
    ttl = float(os.environ.get("CHARTER_POC_SESSION_TTL", "3600"))
    app.state.session_store = TransientSessionStore(ttl_seconds=ttl)
    yield


app = FastAPI(title="Charter POC API", version="0.1.0", lifespan=lifespan)

_cors_origins, _cors_credentials = _cors_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=_cors_credentials,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=list(_EXPOSE_HEADERS),
)


def get_session_store(request: Request) -> TransientSessionStore:
    return request.app.state.session_store


@app.post("/api/parse-charter")
async def parse_charter(file: UploadFile = File(...)) -> JSONResponse:
    """Parse the official charter workbook into JSON (deterministic, no AI)."""
    name = (file.filename or "").lower()
    if not name.endswith(".xlsx"):
        raise HTTPException(status_code=400, detail="Expected a .xlsx charter workbook.")
    raw = await file.read()
    try:
        result = parse_official_charter_workbook(raw)
    except CharterStructureError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    log_charter_upload_parsed(file.filename, len(raw), raw)
    return JSONResponse(content=result.model_dump(mode="json"))


@app.post("/api/sessions")
def create_session(store: TransientSessionStore = Depends(get_session_store)) -> JSONResponse:
    """Create a transient server-side session (work dir). Visible only to this session id until TTL/export."""
    sid = store.create()
    return JSONResponse(content={"session_id": sid})


@app.get("/lite", response_class=HTMLResponse, include_in_schema=False)
def charter_lite_ui() -> str:
    """Minimal browser UI: session + charter parse — works without Node/npm (full app still needs React build)."""
    return LITE_UI_HTML


@app.get("/ui", response_class=HTMLResponse, include_in_schema=False)
def static_ui_preview() -> str:
    """Same markup as ``frontend/ui-preview.html`` (open that file via file:// for offline viewing)."""
    return load_mock_ui_html()


@app.get("/", include_in_schema=False, response_model=None)
def root_page() -> RedirectResponse | HTMLResponse:
    """Redirect to built SPA when present; otherwise static UI preview (same as /ui)."""
    if _spa_ready():
        return RedirectResponse(url="/app/", status_code=302)
    return HTMLResponse(content=load_mock_ui_html())


@app.post("/api/export/package")
def export_package(
    body: ExportPackageRequest,
    background_tasks: BackgroundTasks,
    store: TransientSessionStore = Depends(get_session_store),
) -> Response:
    """Build zip with active POC outputs only; destroy session work dir after response (F-11)."""
    rec = store.get(body.session_id)
    if rec is None:
        raise HTTPException(status_code=404, detail="Unknown or expired session_id.")

    timeline_tpl, kickoff_tpl = resolve_template_paths()
    try:
        zip_bytes, headers = run_poc_export(
            work_dir=rec.work_dir,
            selected_artifact_ids=set(body.selected_artifact_ids),
            source_facts=body.source_facts,
            section_overrides=body.section_overrides,
            timeline_rows=list(body.timeline_rows),
            approvals=dict(body.approvals),
            metrics={
                "overall_confidence_percent": body.metrics.overall_confidence_percent,
                "assumption_count": body.metrics.assumption_count,
            },
            timeline_template=timeline_tpl,
            kickoff_template=kickoff_tpl,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    sid = body.session_id

    def _cleanup() -> None:
        store.destroy(sid)

    background_tasks.add_task(_cleanup)

    return Response(
        content=zip_bytes,
        media_type="application/zip",
        headers={
            "Content-Disposition": 'attachment; filename="charter_poc_outputs.zip"',
            **_stringify_header_values(headers),
        },
    )


def _stringify_header_values(h: dict[str, str]) -> dict[str, str]:
    out: dict[str, str] = {}
    for k, v in h.items():
        if k in _EXPOSE_HEADERS:
            out[k] = v
    return out


if _spa_ready():
    app.mount(
        "/app",
        StaticFiles(directory=str(_FRONTEND_DIST), html=True),
        name="spa",
    )
