"""Check an AI-drafted register update before a person reviews it.

The model proposes; this script checks the proposal against the project data; a person decides.

    python ai-workflow/validate_extraction.py ai-workflow/examples/2026-12-08_PRJ-001_ai_draft.json

Checks:
  * structure and allowed values (schema in prompts/meeting-notes-to-register.md)
  * owners are known people who attended the meeting
  * due dates are ISO dates on or after the meeting date
  * referenced risk / issue IDs exist and belong to the project
  * new actions that look like existing open actions (possible duplicates)
  * anything not marked high confidence
Writes a Markdown review checklist next to the input file and exits 1 if there are blocking errors.
"""

from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = json.loads((ROOT / "data" / "output" / "brickops.json").read_text(encoding="utf-8"))
PEOPLE = {p["name"]: p["id"] for p in DB["people"]}
CR_TYPES = {"Schedule Change", "Budget Change", "Scope Change", "Technical Change", "Resource Change", "Requirement Change"}
STOP = {"the", "a", "an", "for", "of", "to", "and", "with", "in", "on", "by", "new", "update", "check"}


def words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}


def similarity(a: str, b: str) -> float:
    wa, wb = words(a), words(b)
    return len(wa & wb) / len(wa | wb) if wa and wb else 0.0


def iso(value) -> date | None:
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        return None


def validate(draft: dict) -> tuple[list[str], list[str], list[str]]:
    errors, warnings, info = [], [], []
    meeting = draft.get("meeting") or {}
    pid = meeting.get("project_id")
    mdate = iso(meeting.get("date"))
    if pid not in {p["id"] for p in DB["projects"]}:
        errors.append(f"Unknown project `{pid}`.")
    if not mdate:
        errors.append("Meeting date is missing or not ISO.")
    attendees = set(meeting.get("attendees") or [])
    for a in attendees - PEOPLE.keys():
        errors.append(f"Attendee `{a}` is not in the people list.")

    open_actions = [a for a in DB["actions"] if a["projectId"] == pid and a["status"] == "Open"]
    for i, act in enumerate(draft.get("actions", []), 1):
        label = f"Action {i} \"{act.get('title', '')}\""
        owner, due = act.get("owner"), iso(act.get("due_date"))
        if not act.get("title"):
            errors.append(f"{label}: no title.")
        if owner is None:
            errors.append(f"{label}: no owner. Assign one before saving.")
        elif owner not in PEOPLE:
            errors.append(f"{label}: owner `{owner}` is not a known person.")
        elif owner not in attendees:
            warnings.append(f"{label}: owner `{owner}` did not attend. Confirm they accept the action.")
        if due is None:
            errors.append(f"{label}: no valid due date.")
        elif mdate and due < mdate:
            errors.append(f"{label}: due date {due} is before the meeting.")
        if act.get("confidence") != "high":
            warnings.append(f"{label}: confidence `{act.get('confidence')}`. Source phrase: \"{act.get('date_source')}\".")
        for ex in open_actions:
            s = similarity(act.get("title", ""), ex["title"])
            if s >= 0.5:
                warnings.append(f"{label}: looks like existing {ex['id']} \"{ex['title']}\" (similarity {s:.0%}). Update it instead of creating a new one?")

    project_risks = {r["id"] for r in DB["risks"] if r["projectId"] == pid}
    for r in draft.get("risk_updates", []):
        if r.get("risk_id") not in project_risks:
            errors.append(f"Risk update refers to `{r.get('risk_id')}`, which is not a risk of {pid}.")
        elif r.get("change") == "score_down":
            warnings.append(f"{r['risk_id']}: score reduction proposed. The risk owner must set the new likelihood/impact.")
    project_issues = {i["id"] for i in DB["issues"] if i["projectId"] == pid}
    for u in draft.get("issue_updates", []):
        if u.get("issue_id") not in project_issues:
            errors.append(f"Issue update refers to `{u.get('issue_id')}`, which is not an issue of {pid}.")
    for c in draft.get("change_requests", []):
        if c.get("type") not in CR_TYPES:
            errors.append(f"Change request \"{c.get('title')}\": type `{c.get('type')}` is not allowed.")
        existing = [x for x in DB["changeRequests"] if x["projectId"] == pid and similarity(x["title"], c.get("title", "")) >= 0.6]
        if existing:
            info.append(f"Change request \"{c.get('title')}\" matches existing {existing[0]['id']} ({existing[0]['status']}). Link, do not duplicate.")
    for q in draft.get("open_questions", []):
        warnings.append(f"Open question from the model: {q}")
    return errors, warnings, info


def main(path: str) -> int:
    src = Path(path)
    draft = json.loads(src.read_text(encoding="utf-8"))
    errors, warnings, info = validate(draft)
    lines = [f"# Review checklist — {src.name}", "",
             f"{len(draft.get('actions', []))} actions, {len(draft.get('risk_updates', []))} risk updates, "
             f"{len(draft.get('decisions', []))} decisions, {len(draft.get('change_requests', []))} change requests proposed.", "",
             "## Must fix before saving", ""] + [f"- [ ] {e}" for e in errors or ["None"]] + \
            ["", "## Check with a person", ""] + [f"- [ ] {w}" for w in warnings or ["None"]] + \
            ["", "## Notes", ""] + [f"- {n}" for n in info or ["None"]] + \
            ["", "## Reviewer sign-off", "", "- [ ] Every action has one owner who agreed to it",
             "- [ ] Dates checked against the meeting notes", "- [ ] Nothing in the draft that was not said in the meeting",
             "- [ ] Confidential or personal remarks removed", "", "Reviewed by: ____________  Date: ________"]
    out = src.with_name(src.stem + "_review.md")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(errors)} blocking, {len(warnings)} to check, {len(info)} notes -> {out.relative_to(ROOT)}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "ai-workflow" / "examples" / "2026-12-08_PRJ-001_ai_draft.json")))
