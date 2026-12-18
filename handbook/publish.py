"""Publish Markdown that already lives in the repository, without copying it.

The governance, Power Platform, Power BI and AI workflow documents are written for GitHub.
GitHub Markdown and Python-Markdown disagree on a few details, and relative links that work in
the repository break on a website. This module fixes both while the site is built.
"""

from __future__ import annotations

import posixpath
import re
from urllib.parse import quote, unquote

REPO = "https://github.com/tomasz-grzeskowiak/brickops"

# repository file -> page in the handbook
PUBLISHED = {
    "governance/README.md": "admin/governance.md",
    "governance/PROCESS_MAPS.md": "admin/process-maps.md",
    "power-platform/SHAREPOINT_DESIGN.md": "admin/sharepoint.md",
    "power-platform/POWER_AUTOMATE_FLOWS.md": "admin/flows.md",
    "power-platform/POWER_APPS_DESIGN.md": "admin/power-apps.md",
    "CASE_STUDY.md": "prj-001/case-study.md",
    "governance/STAGE_GATES.md": "prj-001/stage-gates.md",
    "governance/RACI.md": "prj-001/raci.md",
    "governance/STAKEHOLDERS.md": "prj-001/stakeholders.md",
    "analytics/power-bi/README.md": "tech/power-bi.md",
    "ai-workflow/README.md": "tech/ai-workflow.md",
    "docs/KPI_DICTIONARY.md": "reference/kpi-dictionary.md",
}

FENCE = re.compile(r"^\s*(```|~~~)")
ITEM = re.compile(r"^(\s*)([*+-]|\d+\.)\s+")
NODE_STYLE = re.compile(r"^(\s*style \w+) fill:#\w+,stroke:(#\w+)", re.MULTILINE)
LINK = re.compile(r"(!?\[[^\]]*\])\(([^)\s]+)\)")


def to_python_markdown(text: str) -> str:
    """Blank line before a list, and four spaces for content nested in a numbered list."""
    out: list[str] = []
    in_fence = in_numbered = False
    for line in text.splitlines():
        fence = bool(FENCE.match(line))
        if in_numbered and re.match(r"^ {2,3}\S", line):
            line = "    " + line.lstrip()
        if not in_fence and not fence:
            item = ITEM.match(line)
            if item and not item[1]:
                previous = out[-1] if out else ""
                if previous.strip() and not ITEM.match(previous) and not previous.startswith(" "):
                    out.append("")
                in_numbered = item[2][0].isdigit()
            elif line.strip() and not line.startswith(" "):
                in_numbered = False
        if fence:
            in_fence = not in_fence
        out.append(line)
    return "\n".join(out) + "\n"


def asset_path(repo_path: str) -> str:
    return "assets/" + posixpath.basename(repo_path)


def rewrite_links(text: str, source: str, published: dict[str, str] = PUBLISHED) -> str:
    """Relative links go to the handbook page if there is one, otherwise to the file on GitHub."""
    page_dir = posixpath.dirname(published[source]) or "."

    def replace(match: re.Match) -> str:
        label, target = match.groups()
        if re.match(r"^([a-z]+:|#|/)", target):
            return match[0]
        path, _, anchor = target.partition("#")
        path = posixpath.normpath(posixpath.join(posixpath.dirname(source), unquote(path)))
        if path in published:
            url = posixpath.relpath(published[path], page_dir) + (f"#{anchor}" if anchor else "")
        elif label.startswith("!"):
            url = posixpath.relpath(asset_path(path), page_dir)
        else:
            url = f"{REPO}/blob/main/{quote(path)}"
        return f"{label}({url})"

    lines, in_fence = [], False
    for line in text.splitlines():
        if FENCE.match(line):
            in_fence = not in_fence
        lines.append(line if in_fence else LINK.sub(replace, line))
    return "\n".join(lines) + "\n"


def images(text: str, source: str) -> list[str]:
    """Repository paths of the local images that a document shows."""
    found = [t for label, t in LINK.findall(text) if label.startswith("!") and not re.match(r"^[a-z]+:", t)]
    return [posixpath.normpath(posixpath.join(posixpath.dirname(source), unquote(t))) for t in found]


def publish(text: str, source: str) -> str:
    # Pale fills hide the light text of dark mode. A tint of the border colour works in both modes.
    text = NODE_STYLE.sub(r"\1 fill:\2,fill-opacity:0.15,stroke:\2", text)
    return rewrite_links(to_python_markdown(text), source)
