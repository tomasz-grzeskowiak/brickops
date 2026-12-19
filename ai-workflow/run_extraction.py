"""Send meeting notes to a local model and save its draft, unedited.

    python ai-workflow/run_extraction.py                 # every meeting in expected.json
    python ai-workflow/run_extraction.py 2026-12-08_PRJ-001

Needs Ollama (https://ollama.com) with the model pulled: ollama pull qwen3:8b
The model runs on this computer, so the notes do not leave it.
The prompt is read from prompts/meeting-notes-to-register.md, so the file people read is the file the model gets.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.request
from datetime import date, timedelta
from pathlib import Path

from validate_extraction import CR_TYPES

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
EXAMPLES = HERE / "examples"
HOST = "http://127.0.0.1:11434"
MODEL = os.environ.get("BRICKOPS_MODEL", "qwen3:8b")
OPTIONS = {"temperature": 0, "seed": 42, "num_ctx": 8192}


def calendar(meeting: date) -> str:
    """Three weeks of weekdays and dates. Models are poor at date arithmetic, so the code does it."""
    days = [meeting + timedelta(days=n) for n in range(22)]
    return "\n".join(f"{d:%a} {d.isoformat()}" + (" (meeting)" if d == meeting else "") for d in days)


def schema(project_id: str, meeting_date: str) -> dict:
    """The prompt's schema as JSON Schema. Ollama then cannot return a value that is not allowed."""
    text, level = {"type": "string"}, {"enum": ["high", "medium", "low"]}
    maybe = {"type": ["string", "null"]}
    number = {"type": ["number", "null"]}

    def record(**fields) -> dict:
        return {"type": "object", "properties": fields, "required": list(fields)}

    def items(**fields) -> dict:
        return {"type": "array", "items": record(**fields)}

    return record(
        meeting=record(project_id={"const": project_id}, date={"const": meeting_date}, attendees={"type": "array", "items": text}),
        actions=items(id=maybe, title=text, owner=maybe, due_date=maybe, date_source=maybe, source={"const": "Meeting"}, confidence=level),
        risk_updates=items(risk_id=text, change={"enum": ["score_up", "score_down", "status", "comment"]}, comment=text, confidence=level),
        issue_updates=items(issue_id=text, comment=text),
        decisions=items(title=text, decision=text, decided_by={"enum": ["meeting", "steering committee", None]}),
        change_requests=items(id=maybe, title=text, type={"enum": sorted(CR_TYPES)}, cost_impact_eur=number, schedule_impact_days=number),
        open_questions={"type": "array", "items": text},
    )


def prompt_parts() -> tuple[str, str]:
    text = (HERE / "prompts" / "meeting-notes-to-register.md").read_text(encoding="utf-8")
    system, user = text.split("**System / instructions**", 1)[1].split("**User**", 1)
    return system.strip(), user.strip()


def call(path: str, body: dict | None = None) -> dict:
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(HOST + path, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=900) as response:
        return json.load(response)


def run(key: str, notes_file: str, projects: dict[str, str]) -> Path:
    notes = (EXAMPLES / notes_file).read_text(encoding="utf-8")
    meeting_date, project_id = key.split("_")
    system, user = prompt_parts()
    for name, value in {"project_id": project_id, "project_name": projects[project_id],
                        "meeting_date": meeting_date, "calendar": calendar(date.fromisoformat(meeting_date)), "notes": notes.strip()}.items():
        user = user.replace("{{" + name + "}}", value)
    started = time.perf_counter()
    reply = call("/api/chat", {"model": MODEL, "stream": False, "think": False, "format": schema(project_id, meeting_date), "options": OPTIONS,
                               "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]})
    seconds = time.perf_counter() - started
    draft = json.loads(re.sub(r"^```(?:json)?|```$", "", reply["message"]["content"].strip()))
    digest = next(m["digest"] for m in call("/api/tags")["models"] if m["name"] == MODEL)
    record = {"_run": {"model": MODEL, "digest": digest[:12], "ran_at": reply["created_at"][:10],
                       "options": OPTIONS, "edited": False}, **draft}
    out = EXAMPLES / f"{key}_ai_draft.json"
    out.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{out.relative_to(ROOT)}  {seconds:.0f} s, {reply['prompt_eval_count']} tokens in, {reply['eval_count']} out")
    return out


def main(only: list[str]) -> None:
    cases = {k: v for k, v in json.loads((HERE / "expected.json").read_text(encoding="utf-8")).items() if k != "_note"}
    db = json.loads((ROOT / "data" / "output" / "brickops.json").read_text(encoding="utf-8"))
    projects = {p["id"]: p["name"] for p in db["projects"]}
    for key in only or cases:
        run(key, cases[key]["notes"], projects)


if __name__ == "__main__":
    main(sys.argv[1:])
