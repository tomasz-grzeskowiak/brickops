"""Score the model's drafts against expected.json, and show which mistakes the validator flagged.

    python ai-workflow/evaluate.py                # current drafts and the first run
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from validate_extraction import validate

HERE = Path(__file__).resolve().parent
EXAMPLES = HERE / "examples"


def match(expected: dict, actions: list[dict], used: set[int]) -> int | None:
    for keyword in expected["any"]:
        for i, action in enumerate(actions):
            if i not in used and keyword in f"{action.get('id') or ''} {action.get('title') or ''}".lower():
                return i
    return None


def score(case: dict, draft: dict, notes: str) -> tuple[dict[str, tuple[int, int]], list[tuple[str, bool]]]:
    """Right/total per category, and the list of mistakes with whether the validator flagged each one."""
    errors, warnings, info = validate(draft, notes)
    findings = [f for f in errors + warnings + info if "confidence `" not in f and "Open question" not in f]
    actions, used, mistakes = draft.get("actions", []), set(), []
    found = owners = dues = 0
    for expected in case["actions"]:
        i = match(expected, actions, used)
        if i is None:
            mistakes.append((f"missed action: {expected['about']}", False))
            continue
        used.add(i)
        found += 1
        mine = [f for f in findings if f.startswith(f"Action {i + 1} ")]
        if actions[i].get("owner") == expected["owner"]:
            owners += 1
        else:
            mistakes.append((f"owner `{actions[i].get('owner')}`, expected `{expected['owner']}`: {expected['about']}", any("owner" in f for f in mine)))
        if actions[i].get("due_date") in (expected["due"] or [None]):
            dues += 1
        else:
            mistakes.append((f"due `{actions[i].get('due_date')}`, expected `{' or '.join(expected['due'] or ['null'])}`: {expected['about']}",
                             any("due date" in f or "source phrase" in f for f in mine)))
    for i, action in enumerate(actions):
        if i not in used:
            mistakes.append((f"extra action: {action.get('title')}", any(f.startswith(f"Action {i + 1} ") for f in findings)))
    risks = {r.get("risk_id"): r.get("change") for r in draft.get("risk_updates", [])}
    risks_ok = sum(risks.get(k) in allowed for k, allowed in case["risks"].items())
    mistakes += [(f"{k}: `{risks.get(k)}`, expected {' or '.join(a)}", False) for k, a in case["risks"].items() if risks.get(k) not in a]
    issues = {u.get("issue_id") for u in draft.get("issue_updates", [])}
    issues_ok = sum(i in issues for i in case["issues"])
    mistakes += [(f"{i}: no update", False) for i in case["issues"] if i not in issues]
    requests = len(draft.get("change_requests", []))
    if requests != case["change_requests"]:
        mistakes.append((f"{requests} change request(s), expected {case['change_requests']}", any(f.startswith("Change request") for f in findings)))
    if draft["meeting"].get("project_id") != case["project_id"]:
        mistakes.append((f"project `{draft['meeting'].get('project_id')}`, expected `{case['project_id']}`", any(f.startswith("Unknown project") for f in findings)))
    n = len(case["actions"])
    return {"actions found": (found, n), "right owner": (owners, n), "right due date": (dues, n),
            "risk updates": (risks_ok, len(case["risks"])), "issue updates": (issues_ok, len(case["issues"]))}, mistakes


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    all_cases = {k: v for k, v in json.loads((HERE / "expected.json").read_text(encoding="utf-8")).items() if k != "_note"}
    seen = {k: c for k, c in all_cases.items() if not c.get("held_out")}
    unseen = {k: c for k, c in all_cases.items() if c.get("held_out")}
    for label, folder, cases in (("First run", EXAMPLES / "first-run", seen), ("Current run, same meetings", EXAMPLES, seen),
                                 ("Current run, held-out meeting", EXAMPLES, unseen)):
        totals: dict[str, list[int]] = {}
        lines: list[str] = []
        flagged = count = 0
        for key, case in cases.items():
            draft = json.loads((folder / f"{key}_ai_draft.json").read_text(encoding="utf-8"))
            notes = (EXAMPLES / case["notes"]).read_text(encoding="utf-8")
            result, mistakes = score({**case, "project_id": key.split("_")[1]}, draft, notes)
            for name, (right, total) in result.items():
                entry = totals.setdefault(name, [0, 0])
                entry[0] += right
                entry[1] += total
            for text, caught in mistakes:
                count += 1
                flagged += caught
                lines.append(f"  {'flagged' if caught else 'MISSED '}  {key}  {text}")
        print(f"\n{label}: " + ", ".join(f"{name} {a}/{b}" for name, (a, b) in totals.items()))
        print(f"  {count} mistakes, {flagged} flagged by the validator")
        print("\n".join(lines))


if __name__ == "__main__":
    main()
