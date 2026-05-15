from __future__ import annotations

from charter_poc.kickoff.constants import BUDGET_FACT_FIELD_IDS
from charter_poc.schema.project import SourceFacts


def _non_empty_budget_values(facts: SourceFacts) -> dict[str, str]:
    out: dict[str, str] = {}
    for fid in BUDGET_FACT_FIELD_IDS:
        raw = getattr(facts, fid, None)
        if raw is None:
            continue
        s = str(raw).strip()
        if s:
            out[fid] = s
    return out


def resolve_budget_overview_markdown(
    facts: SourceFacts,
    *,
    confirmed_field_id: str | None,
) -> tuple[str, list[str]]:
    """Never auto-select among multiple budget lines without explicit confirmation (POC)."""
    warnings: list[str] = []
    populated = _non_empty_budget_values(facts)

    if not populated:
        body = (
            "## Budget overview (template — slide 5)\n"
            "- **Funding summary:** TBD — no budget lines were captured from the charter.\n"
            "- **POC rule:** ambiguous funding values are not auto-mapped without explicit confirmation."
        )
        return body, warnings

    if len(populated) == 1:
        fid, val = next(iter(populated.items()))
        human = fid.replace("budget_", "").replace("_", " ")
        body = (
            "## Budget overview (template — slide 5)\n"
            f"- **Funding summary ({human}):** {val}\n"
            "- **POC rule:** values mirror the charter field shown above; other budget lines were empty."
        )
        return body, warnings

    if confirmed_field_id and confirmed_field_id in populated:
        val = populated[confirmed_field_id]
        human = confirmed_field_id.replace("budget_", "").replace("_", " ")
        body = (
            "## Budget overview (template — slide 5)\n"
            f"- **Funding summary ({human} — user confirmed):** {val}\n"
            "- **POC rule:** only the confirmed charter budget line is shown; other lines remain in the source workbook."
        )
        return body, warnings

    if confirmed_field_id and confirmed_field_id not in populated:
        warnings.append(
            "Confirmed budget field id does not match a populated charter budget line; "
            "deck shows TBD until a valid confirmation is provided."
        )

    warnings.append(
        "Budget: multiple charter budget lines are populated; ambiguous mapping is blocked until "
        "explicit confirmation identifies which charter field feeds the deck (POC — no silent selection)."
    )
    lines = "\n".join(f"- _{k}_: (charter value withheld pending confirmation — use TBD in deck)" for k in populated)
    body = (
        "## Budget overview (template — slide 5)\n"
        "- **Funding summary:** TBD — multiple budget lines are populated; confirm which charter field maps to this slide.\n"
        f"{lines}\n"
        "- **POC rule:** do not auto-map ambiguous funding values."
    )
    return body, warnings
