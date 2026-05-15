"""Static UI preview — served from ``frontend/ui-preview.html`` (same file you can open via file://)."""

from __future__ import annotations

from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[3]
_UI_PREVIEW_FILE = _REPO_ROOT / "frontend" / "ui-preview.html"

_FALLBACK_HTML = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"/><title>Charter POC</title></head>
<body><p>Missing <code>frontend/ui-preview.html</code> in the repository checkout.</p></body></html>"""


def load_mock_ui_html() -> str:
    """Return the static preview HTML (reads disk each time so edits to ui-preview.html show up without redeploy)."""
    if _UI_PREVIEW_FILE.is_file():
        return _UI_PREVIEW_FILE.read_text(encoding="utf-8")
    return _FALLBACK_HTML
