"""Transient per-session work dirs with TTL sweep (F-11 POC)."""

from __future__ import annotations

import logging
import shutil
import tempfile
import time
import uuid
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger("charter_poc.session")


@dataclass
class SessionRecord:
    session_id: str
    created_at: float
    last_activity: float
    work_dir: Path


class TransientSessionStore:
    """In-memory registry of session work directories. Not for multi-server production."""

    def __init__(self, *, ttl_seconds: float = 3600.0) -> None:
        self._ttl = ttl_seconds
        self._by_id: dict[str, SessionRecord] = {}

    def create(self) -> str:
        self.sweep_expired()
        sid = str(uuid.uuid4())
        work_dir = Path(tempfile.mkdtemp(prefix=f"charter_poc_{sid[:8]}_"))
        now = time.time()
        self._by_id[sid] = SessionRecord(
            session_id=sid,
            created_at=now,
            last_activity=now,
            work_dir=work_dir,
        )
        logger.info(
            "session_created",
            extra={
                "session_id_prefix": sid[:8],
                "work_dir_name": work_dir.name,
            },
        )
        return sid

    def get(self, session_id: str) -> SessionRecord | None:
        rec = self._by_id.get(session_id)
        if rec is None:
            return None
        rec.last_activity = time.time()
        return rec

    def destroy(self, session_id: str) -> None:
        rec = self._by_id.pop(session_id, None)
        if rec is None:
            return
        try:
            shutil.rmtree(rec.work_dir, ignore_errors=True)
        finally:
            logger.info(
                "session_destroyed",
                extra={"session_id_prefix": session_id[:8], "work_dir_name": rec.work_dir.name},
            )

    def sweep_expired(self) -> list[str]:
        """Remove sessions idle longer than TTL. Returns destroyed ids (prefix only in logs)."""
        now = time.time()
        dead: list[str] = []
        for sid, rec in list(self._by_id.items()):
            if now - rec.last_activity > self._ttl:
                dead.append(sid)
        for sid in dead:
            logger.info(
                "session_ttl_expired",
                extra={"session_id_prefix": sid[:8]},
            )
            self.destroy(sid)
        return dead
