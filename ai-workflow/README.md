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

## What is here

| File | Purpose |
| --- | --- |
| `prompts/meeting-notes-to-register.md` | Prompt with rules (no guessed owners or dates, ISO dates, existing IDs only) and a JSON schema |
| `prompts/status-summary-draft.md` | Prompt that drafts the 3–5 sentence steering committee summary from data-model facts |
| `examples/2026-12-08_PRJ-001_coordination_meeting.md` | Raw notes from a fictional PRJ-001 meeting |
| `examples/2026-12-08_PRJ-001_ai_draft.json` | Draft in the prompt's output format. It is illustrative and was written for this example, not captured from a model run |
| `validate_extraction.py` | Checks the draft and writes the review checklist |
| `examples/2026-12-08_PRJ-001_ai_draft_review.md` | Checklist produced by the script |

```powershell
.\.venv\Scripts\python ai-workflow\validate_extraction.py ai-workflow\examples\2026-12-08_PRJ-001_ai_draft.json
```

## What the check caught in the example

* **Missing owner and date.** "Liam K" is not a full name and the due date had passed, so the prompt left both empty and asked a question. The script blocks saving until a person decides.
* **Duplicates.** The business case update is already an overdue action (ACT-056). The CR is already CR-001.
  The dataset is a snapshot from 11 Dec, after this meeting's actions were saved, so the check also shows how it catches a second run or a second note-taker.
* **Medium confidence.** "For 16 Dec" is the meeting date, not a due date. The reviewer set the due date to 14 Dec (decision pages are due two working days before the steering committee), which matches ACT-055.
* **Risk score reduction.** The model can suggest that RSK-003 goes down. Only the risk owner sets the new likelihood and impact.

## Rules for using AI tools on project data

1. Use only tools approved for internal data. Do not paste supplier contracts or personal data into public chatbots.
2. AI drafts; people decide. Every saved entry has a human owner and reviewer.
3. Numbers in reports come from the data model, not from the model's text. The summary prompt may only reuse numbers it was given.
4. Keep the prompt templates under version control and change them like any other process document.

*Fictional organisation, people and meeting. BrickOps is not affiliated with or endorsed by the LEGO Group.*
