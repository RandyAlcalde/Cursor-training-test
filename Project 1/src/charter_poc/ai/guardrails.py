from __future__ import annotations

import re

from charter_poc.ai.models import SectionAiOutput, SuggestionItem
from charter_poc.schema.project import SourceFacts

_PO_REFERENCE = re.compile(r"\bPO[-\s#]*\d+", re.IGNORECASE)
_DOLLAR_AMOUNT = re.compile(r"\$\s*\d")
_NAME_BIGRAM = re.compile(r"\b([A-Z][a-z]{2,})\s+([A-Z][a-z]{2,})\b")

_ALLOW_BIGRAMS: frozenset[str] = frozenset(
    {
        "North America",
        "United States",
        "New York",
        "Latin America",
        "Cost Center",
        "Project Charter",
    }
)

_WITHHELD = "TBD — withheld pending charter confirmation."


def _source_blob(facts: SourceFacts) -> str:
    parts: list[str] = []
    for v in facts.model_dump().values():
        if v is None:
            continue
        parts.append(str(v))
    return " ".join(parts)


def _charter_mentions_dollar(facts: SourceFacts) -> bool:
    return "$" in _source_blob(facts)


def _likely_invented_person_phrase(text: str, blob_lower: str) -> bool:
    for a, b in _NAME_BIGRAM.findall(text):
        bigram = f"{a} {b}"
        if bigram in _ALLOW_BIGRAMS:
            continue
        if bigram.lower() in blob_lower:
            continue
        if a.lower() in blob_lower and b.lower() in blob_lower:
            continue
        return True
    return False


def _violates_guardrails(text: str, *, blob_lower: str, charter_has_dollar: bool) -> bool:
    if _PO_REFERENCE.search(text):
        return True
    if "ACME" in text.upper():
        return True
    if _DOLLAR_AMOUNT.search(text) and not charter_has_dollar:
        return True
    if _likely_invented_person_phrase(text, blob_lower):
        return True
    return False


def sanitize_section(section: SectionAiOutput, facts: SourceFacts) -> SectionAiOutput:
    """Strip/replace AI text that invents entities or financial facts not grounded in the charter."""
    blob = _source_blob(facts)
    blob_lower = blob.lower()
    charter_has_dollar = _charter_mentions_dollar(facts)

    suggestions: list[SuggestionItem] = []
    for item in section.suggestions:
        if _violates_guardrails(item.text, blob_lower=blob_lower, charter_has_dollar=charter_has_dollar):
            suggestions.append(SuggestionItem(text=_WITHHELD, is_assumption=True))
        else:
            suggestions.append(item)

    questions: list[str] = []
    for q in section.questions:
        if _violates_guardrails(q, blob_lower=blob_lower, charter_has_dollar=charter_has_dollar):
            questions.append("Please answer using charter-backed facts only (no new names or PO numbers).")
        else:
            questions.append(q)
    questions = list(dict.fromkeys(questions))

    return section.model_copy(update={"suggestions": suggestions, "questions": questions})
