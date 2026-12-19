# AI-assisted project administration, with a person in the loop

Project assistants spend much of their week turning meetings into register entries: actions, risk updates, decisions and change requests.
This workflow uses an LLM to draft those entries. A script checks the draft against the project data, and a person approves it.
Nothing goes into the registers without that approval.

```mermaid
flowchart LR
    N[Raw meeting notes] --> P[LLM with prompt template<br/>prompts/meeting-notes-to-register.md]
    P --> J[JSON draft]
    J --> V[validate_extraction.py<br/>checks against project data]
    V --> R[Review checklist]
    R --> H{Project assistant<br/>reviews}
    H -- corrected and approved --> L[(SharePoint lists:<br/>actions, risks, CRs)]
    H -- rejected --> N
    style H fill:#FEF3C7,stroke:#D97706
```

## Results of a real run

`qwen3:8b` ran on a laptop through [Ollama](https://ollama.com), so the notes never left the computer. The drafts in `examples/` are the model's own answers, unedited.
They were scored against `expected.json`: what a careful project assistant would take from the same notes, written before the model saw them.

| | First run, 3 meetings | Improved prompt, same 3 meetings | Improved prompt, 1 new meeting |
| --- | :---: | :---: | :---: |
| Actions found | 10 of 12 | 11 of 12 | 4 of 4 |
| Right owner | 9 of 12 | 10 of 12 | 3 of 4 |
| Right due date | 6 of 12 | 8 of 12 | 3 of 4 |
| Actions nobody asked for | 0 | 2 | 4 |

The sample is small: four fictional meetings, one run each. It shows how this model fails, not how often models fail in general.

**What went wrong, and what was done about it**

* **Dates.** The model put "by friday" on a Tuesday, even after the prompt gave it a calendar. The script now works the date out from the source phrase and blocks the entry if they disagree. It flagged all four wrong dates in the current drafts.
* **Owners.** "Liam K" is not on the attendee list, and "Moulding" is a department. The prompt forbids both, and the model wrote them anyway. The script flagged both.
* **Values that are not allowed.** The first run invented a change request type and copied `PRJ-000` from the template. The model's output is now limited to a JSON Schema, so it can no longer return them.
* **Missing actions.** The current draft for PRJ-001 has no action for writing CR-001. No script can see that from the draft alone, so the reviewer compares the draft with the notes.
* **Too many actions.** Asked to miss nothing, the model also turned "next sync" into a task. The reviewer deletes these.

That is why a person approves every line. The model saves typing; it does not replace reading the notes.

The new meeting (PRJ-007) was written after the first run and was not used to change the prompt. The check for dates such as "by 8 jan" was added after its results were known.

## What is here

| File | Purpose |
| --- | --- |
| `prompts/meeting-notes-to-register.md` | Prompt with rules (no guessed owners or dates, ISO dates, existing IDs only) and the output format |
| `prompts/status-summary-draft.md` | Prompt that drafts the 3–5 sentence steering committee summary from data-model facts |
| `run_extraction.py` | Sends the notes to the local model and saves its answer |
| `validate_extraction.py` | Checks a draft against the project data and writes the review checklist |
| `evaluate.py`, `expected.json` | Score the drafts and list every mistake, with or without a flag |
| `test_validate.py` | Tests for the checks. They run before each release |
| `examples/` | Four raw meeting notes, the current drafts and their checklists. `first-run/` holds the drafts from before the prompt changed |

```powershell
ollama pull qwen3:8b                                            # once, about 5 GB
.\.venv\Scripts\python ai-workflow\run_extraction.py            # optional: ask the model again
.\.venv\Scripts\python ai-workflow\validate_extraction.py ai-workflow\examples\2026-12-08_PRJ-001_ai_draft.json
.\.venv\Scripts\python ai-workflow\evaluate.py
```

Validating and scoring need no model. A new run can differ slightly on other hardware.

The project data is a snapshot from 11 December, after the first meeting's actions were saved. That is why the checklist also finds duplicates such as ACT-056 and CR-001, as it would for a second note-taker.

## Rules for using AI tools on project data

1. Use only tools approved for internal data. Do not paste supplier contracts or personal data into public chatbots.
2. AI drafts; people decide. Every saved entry has a human owner and reviewer.
3. Numbers in reports come from the data model, not from the model's text. The summary prompt may only reuse numbers it was given.
4. Keep the prompt templates under version control and change them like any other process document.

*Fictional organisation, people and meeting. BrickOps is not affiliated with or endorsed by the LEGO Group.*
