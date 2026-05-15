"""Extract structured values from F-08 kickoff `body_markdown` for PPTX export (F-10)."""

from __future__ import annotations

import re
_FIELD_LINE_RE = re.compile(r"^\*\*([^*]+):\*\*\s*(.*)$")
_BULLET_RE = re.compile(r"^\s*-\s+(.*)$")

def parse_labeled_fields(markdown: str) -> dict[str, str]:
    """Parse lines like `**Label:** value` (F-08 title / closing pattern)."""
    out: dict[str, str] = {}
    for raw in markdown.splitlines():
        line = raw.strip()
        m = _FIELD_LINE_RE.match(line)
        if m:
            out[m.group(1).strip()] = m.group(2).strip()
    return out


def extract_bullet_lines(markdown: str) -> list[str]:
    """Return text from `- bullet` lines (F-08 schedule / risks / cadences / next steps)."""
    rows: list[str] = []
    for raw in markdown.splitlines():
        m = _BULLET_RE.match(raw)
        if m:
            rows.append(m.group(1).strip())
    return rows


def body_without_heading_lines(markdown: str) -> str:
    """Drop `## ...` headings; keep remaining lines for freeform placeholders."""
    lines: list[str] = []
    for raw in markdown.splitlines():
        s = raw.strip()
        if s.startswith("##"):
            continue
        lines.append(raw.rstrip())
    return "\n".join(lines).strip()


def title_slide_parts(markdown: str) -> tuple[str, str]:
    """Main title text and subtitle block for slide 1."""
    fields = parse_labeled_fields(markdown)
    title = fields.get("Project name", "TBD")
    lines = [
        f"Submitted by: {fields.get('Submitted by', 'TBD')}",
        f"Solution owner: {fields.get('Solution owner', 'TBD')}",
        f"EIT VP: {fields.get('EIT VP', 'TBD')}",
    ]
    return title, "\n".join(lines)


def closing_title_line(markdown: str) -> str:
    fields = parse_labeled_fields(markdown)
    return fields.get("Closing title", "TBD — project kickoff")
