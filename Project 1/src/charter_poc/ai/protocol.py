from __future__ import annotations

from typing import Protocol

from charter_poc.ai.models import AiRequestContext, SectionAiOutput


class AiProvider(Protocol):
    """Pluggable AI backend. Tests use :class:`FakeAiProvider`; wire a real client later."""

    def generate(self, context: AiRequestContext) -> list[SectionAiOutput]:
        """Return one section payload per requested kickoff section id (pre-guardrails)."""
        ...
