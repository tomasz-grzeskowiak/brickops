# Role alignment

This project was built with one role in mind: **Student Worker – MD&I, Material Handling Systems, Strategic Projects** (Billund).
The student worker supports project managers in a department that designs and implements manufacturing and material handling systems.
This table maps each requirement in the posting to the part of BrickOps that shows it.

> BrickOps is an independent portfolio project. It uses no confidential information and no LEGO Group material, brand assets or data.
> Every organisation, project and number in it is fictional. BrickOps is not affiliated with or endorsed by the LEGO Group.

## Tasks in the role

| Task in the posting | What BrickOps shows | Where |
| --- | --- | --- |
| Assist project managers on ad hoc tasks | A week of project-assistant work around one project: register updates from meeting notes, the status report, steering committee slides, the decision paper for CR-001 and the action follow-up | [CASE_STUDY.md](CASE_STUDY.md), [`ai-workflow/`](ai-workflow/), [`governance/`](governance/) |
| Design reports | Weekly status report with RAG per dimension, a reusable template with guidance text, an Excel dashboard, a five-page Power BI report | [`governance/`](governance/), [`analytics/`](analytics/) |
| Design documentation structures | Governance framework, SharePoint library with metadata, versioning and a naming convention, list design, KPI dictionary, data dictionary in the workbook | [`governance/README.md`](governance/README.md), [`power-platform/SHAREPOINT_DESIGN.md`](power-platform/SHAREPOINT_DESIGN.md), [`docs/KPI_DICTIONARY.md`](docs/KPI_DICTIONARY.md) |
| Design processes | As-Is and To-Be maps for weekly reporting, change request approval and material flow; four Power Automate flows that implement the To-Be steps | [`governance/PROCESS_MAPS.md`](governance/PROCESS_MAPS.md), [`power-platform/POWER_AUTOMATE_FLOWS.md`](power-platform/POWER_AUTOMATE_FLOWS.md) |
| Design presentations | Ten-slide steering committee deck. Each title states a conclusion, each chart has one message, and the deck ends with a clear decision | [`presentations/`](presentations/) |
| Support governance and reporting | Calculated health rules, risk scoring, change control thresholds, stage gates with criteria, RACI, escalation matrix, reporting calendar | [`governance/`](governance/) |
| Work close to moulding and material handling | Capacity model of a moulding hall and its conveyor, sorting and packaging line: bottleneck, buffer fill time, blocked time, sensitivity and business case | Website Material Flow Lab, workbook sheet *Material Flow* |

## Skills in the posting

| Skill | Evidence |
| --- | --- |
| Advanced Excel | Structured tables, dynamic arrays (FILTER, SORTBY, UNIQUE, LET, XLOOKUP), data validation, conditional formatting, What-If data tables, Scenario Manager with a summary report, PivotTables and a PivotChart with slicers, a Power Query query, and a verification script |
| AI tools | Prompt templates with explicit rules against guessing, recorded runs of a local model with a score, a validator that checks AI output against the data, a reviewer checklist, and rules for using AI on project data |
| Power BI | Star schema, calculated date table, 35 DAX measures with descriptions and display folders, Power Query parameters, a custom theme, five report pages; opened, refreshed and checked in Power BI Desktop |
| PowerApps | Register app design: screens, data sources, Power Fx formulas for risk scoring, approval routing and validation. A working web version of the risk form is on the website's Governance page |
| SharePoint | Communication site, document library with metadata, versioning and content approval, six lists with columns that match the dataset, permissions, and the Power BI connection |
| Process development | As-Is maps with their pain points, To-Be maps, and the changes linked to flows and templates |
| Visual communication | Consistent colour semantics (green, amber, red only for status), the deck, dashboards, and an animated flow diagram |

## What I would bring beyond the posting

I work as a software engineer with data, machine learning and AI. That is why every artefact here is generated and tested, not assembled by hand:
the numbers in Excel, Power BI, the deck and the website come from one dataset and one calculation module, and tests check them.
In a project support role, this means reports that are quick to refresh, give the same answer every week, and can be traced back to their source.

## Honest limits

- The SharePoint, Power Automate and Power Apps parts are designs. Building them needs a Microsoft 365 tenant, which a personal account does not include.
- The material flow model is deliberately simple (steady state, Level 1). It shows how to reason about a bottleneck, not how to simulate a real plant.
- I have not worked inside a moulding plant. The moulding and material handling context comes from public, general knowledge of injection moulding and intralogistics.
