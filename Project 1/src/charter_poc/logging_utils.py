"""Structured logging helpers — never log raw workbook cell payloads (F-11)."""

from __future__ import annotations

import hashlib
import logging
from typing import Any

logger = logging.getLogger("charter_poc")


def charter_upload_log_fields(*, filename: str | None, byte_length: int, raw_bytes: bytes) -> dict[str, Any]:
    """Safe extra dict for parse/upload events (no parsed facts, no raw XML/cells)."""
    digest = hashlib.sha256(raw_bytes).hexdigest()[:16]
    return {
        "charter_filename": filename or "",
        "charter_bytes": byte_length,
        "content_sha256_prefix": digest,
    }


def log_charter_upload_parsed(filename: str | None, byte_length: int, raw_bytes: bytes) -> None:
    logger.info(
        "charter_upload_parsed",
        extra=charter_upload_log_fields(filename=filename, byte_length=byte_length, raw_bytes=raw_bytes),
    )
