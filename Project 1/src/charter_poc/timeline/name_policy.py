from __future__ import annotations

import re

from charter_poc.schema.project import SourceFacts

_NAME_BIGRAM = re.compile(r"\b([A-Z][a-z]{2,})\s+([A-Z][a-z]{2,})\b")

_ALLOWLIST_BIGRAMS: frozenset[str] = frozenset(
    {
        "North America",
        "United States",
        "New York",
        "Latin America",
        "Cost Center",
        "Project Charter",
    }
)


def _source_blob(facts: SourceFacts) -> str:
    parts: list[str] = []
    for v in facts.model_dump().values():
        if v is None:
            continue
        parts.append(str(v))
    return " ".join(parts)


def _charter_name_fields_blob(facts: SourceFacts) -> str:
    parts: list[str] = []
    for attr in ("submitted_by", "solution_owner", "eit_vp"):
        v = getattr(facts, attr, None)
        if v:
            parts.append(str(v))
    return " ".join(parts)


def allowed_person_bigrams(
    facts: SourceFacts,
    user_confirmed_assignee_names: frozenset[str],
) -> frozenset[str]:
    """Person-like bigrams that may appear in tasks: charter name fields + user confirmations."""
    found: set[str] = set(_ALLOWLIST_BIGRAMS)
    for phrase in user_confirmed_assignee_names:
        phrase = phrase.strip()
        if phrase:
            found.add(phrase)
            for a, b in _NAME_BIGRAM.findall(phrase):
                found.add(f"{a} {b}")
    name_blob = _charter_name_fields_blob(facts)
    for a, b in _NAME_BIGRAM.findall(name_blob):
        found.add(f"{a} {b}")
    return frozenset(found)


def task_contains_unauthorized_person_bigram(
    task_description: str,
    *,
    charter_blob_lower: str,
    allowed_bigrams: frozenset[str],
) -> bool:
    """True if a likely person bigram appears but is not charter- or policy-backed."""
    for a, b in _NAME_BIGRAM.findall(task_description):
        bigram = f"{a} {b}"
        if bigram in allowed_bigrams:
            continue
        if bigram.lower() in charter_blob_lower:
            continue
        if a.lower() in charter_blob_lower and b.lower() in charter_blob_lower:
            continue
        return True
    return False


def sanitize_task_assignee_policy(
    task_description: str,
    *,
    facts: SourceFacts,
    user_confirmed_assignee_names: frozenset[str],
) -> tuple[str, str]:
    """Return (new_description, extra_comment) when invented assignees must be stripped."""
    blob_lower = _source_blob(facts).lower()
    allowed = allowed_person_bigrams(facts, user_confirmed_assignee_names)
    if not task_contains_unauthorized_person_bigram(
        task_description, charter_blob_lower=blob_lower, allowed_bigrams=allowed
    ):
        return task_description, ""
    return (
        "TBD — scheduling placeholder (named owner not confirmed).",
        "User follow-up: confirm who owns this task before locking the schedule.",
    )
