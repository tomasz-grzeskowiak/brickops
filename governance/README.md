# Governance framework

This is how BrickWorks' fictional Manufacturing Design & Implementation (MD&I) department runs its capital projects.
It covers the reporting cycle, the status rules, the stage gates and the change control process.
Most of the documents in this folder are generated from the same dataset as the Excel workbook, the Power BI report and the deck.
A status therefore means the same thing everywhere.

| Document | Purpose |
| --- | --- |
| [PRJ-001 Weekly Status Report - 2026-W50.docx](PRJ-001%20Weekly%20Status%20Report%20-%202026-W50.docx) ([PDF](PRJ-001%20Weekly%20Status%20Report%20-%202026-W50.pdf)) | Filled weekly report for the steering committee week |
| [Weekly Status Report - Template.docx](Weekly%20Status%20Report%20-%20Template.docx) | Template with guidance text, for any project |
| [STAGE_GATES.md](STAGE_GATES.md) | Six gates with criteria and the PRJ-001 status |
| [RACI.md](RACI.md) | Who is responsible, accountable, consulted and informed for 8 activities |
| [STAKEHOLDERS.md](STAKEHOLDERS.md) | Influence and interest map with engagement approach |
| [PROCESS_MAPS.md](PROCESS_MAPS.md) | As-Is and To-Be maps: weekly reporting, change requests, material flow |
| [../docs/KPI_DICTIONARY.md](../docs/KPI_DICTIONARY.md) | Definitions of every KPI and status rule |
| `build_governance.py` | Regenerates the report, template and Markdown views from the dataset |

## Reporting cycle

| When | What | Who |
| --- | --- | --- |
| Monday | Update risks, issues and actions in the project lists | Project assistant, task owners |
| Wednesday | Cost forecast and milestone forecast updated | Project manager, controller |
| Thursday 12:00 | Weekly status report submitted to the PMO library | Project manager (A), project assistant (R) |
| Thursday 14:00 | Portfolio dashboard refreshed; exceptions listed | PMO |
| Friday | Portfolio review: projects needing attention only | Portfolio manager, project managers |
| Monthly | Steering committee per strategic project | Sponsor, project manager |

Reporting by exception: the portfolio review discusses only projects that are At Risk, Delayed or Critical, overdue milestones,
critical risks or change requests waiting for a decision.

## Project health

Health is calculated, not chosen. The same rule runs in the dataset generator, the Excel workbook (`tblProjects[Rule health]`) and the KPI dictionary.

| Health | Rule (first match wins; only active projects) |
| --- | --- |
| Critical | Forecast ≥10% over budget, or the planned end date has passed, or a milestone is more than 30 days overdue |
| Delayed | At least one milestone overdue |
| At Risk | Forecast ≥3% over budget, or at least one open critical risk (score 20–25) |
| On Track | None of the above |
| Not applicable | Project is Closed, Cancelled or On Hold |

A project manager can explain the status in the report but cannot override the calculated value.
If the rule gives the wrong answer, the KPI dictionary is changed for everybody.

## Risk scoring

Score = likelihood (1–5) × impact (1–5). Low 1–4 · Medium 5–11 · High 12–19 · Critical 20–25.
Critical risks are escalated to the sponsor within two working days (see the Power Automate flow design).

## Change control

Any change to approved scope, schedule (more than 5 working days), budget or resources needs a change request.

| Impact | Approver |
| --- | --- |
| < €25,000 and < 10 days | Project manager, recorded in the change log |
| < €100,000 and < 30 days | Sponsor |
| ≥ €100,000 or ≥ 30 days or scope outside the business case | Steering committee |

Statuses: Draft → Submitted → Under Review → Approved / Rejected / Returned for Revision → Implemented (or Withdrawn).
Approval lead time is measured from Submitted to the decision date.

## Escalation

| Trigger | Escalate to | Within |
| --- | --- | --- |
| New critical risk | Sponsor | 2 working days |
| Milestone overdue > 14 days | Portfolio review | Next Friday |
| Forecast ≥ 10% over budget | Steering committee | Next meeting, or ad hoc |
| Safety-related issue | Site EHS and sponsor | Same day |

*Fictional organisation. BrickOps is not affiliated with or endorsed by the LEGO Group.*
