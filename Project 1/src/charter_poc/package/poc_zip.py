"""Zip only active POC outputs (F-11)."""

from __future__ import annotations

import io
import zipfile
from pathlib import Path


def build_poc_zip_bytes(files: dict[str, Path]) -> bytes:
    """``files`` maps archive member name -> absolute path on disk. Skips missing paths."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for arcname, path in files.items():
            if path.is_file():
                zf.write(path, arcname=arcname)
    return buf.getvalue()
