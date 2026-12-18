# Turn meeting notes into entries

An AI tool can draft actions, risk updates and change requests from your notes. A script then checks the draft against the project data, and you decide what is saved.

!!! warning "Before you paste anything"
    Use only a tool your organisation has approved for internal data. Do not paste supplier contracts or personal data into a public chatbot.

## Steps

1. Take notes as usual. Full names and exact dates give a better draft.
2. Open the [prompt template](https://github.com/tomasz-grzeskowiak/brickops/blob/main/ai-workflow/prompts/meeting-notes-to-register.md), fill in the project and the meeting date, and paste your notes.
3. Save the answer as a `.json` file.
4. Run the check:

    ```powershell
    .\.venv\Scripts\python ai-workflow\validate_extraction.py ai-workflow\examples\2026-12-08_PRJ-001_ai_draft.json
    ```

5. Open the review checklist that the script writes next to your file.
6. Fix everything under *Must fix before saving*. Decide on each line under *Check with a person*.
7. Sign the checklist and enter the approved items in the registers.

## What the check finds

| Finding | What to do |
| --- | --- |
| No owner or no due date | Ask the person. Do not guess |
| The owner was not in the meeting | Confirm that they accept the action |
| Looks like an existing action | Update the existing one instead of adding a second |
| Risk score goes down | Ask the risk owner to set the new likelihood and impact |
| Matches an existing change request | Link to it |

The [AI workflow](../tech/ai-workflow.md) page explains how the prompt and the check work, with a full example.
