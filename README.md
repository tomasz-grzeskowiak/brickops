<h1 align="center">BrickOps</h1>

<p align="center"><strong>A project support kit for manufacturing projects: Excel, Power BI, governance, Power Platform designs and an interactive case study, all built on one dataset.</strong></p>

<p align="center">
  <a href="https://tomasz-grzeskowiak.github.io/brickops/"><img alt="Live site" src="https://img.shields.io/badge/live-case%20study-F2C230?style=flat-square"></a>
  <a href="https://github.com/tomasz-grzeskowiak/brickops/actions/workflows/deploy-site.yml"><img alt="Deploy" src="https://img.shields.io/github/actions/workflow/status/tomasz-grzeskowiak/brickops/deploy-site.yml?branch=main&style=flat-square&label=lint%20%C2%B7%20test%20%C2%B7%20deploy"></a>
  <img alt="Excel" src="https://img.shields.io/badge/Excel-dynamic%20arrays%20%C2%B7%20Power%20Query-217346?style=flat-square">
  <img alt="Power BI" src="https://img.shields.io/badge/Power%20BI-PBIP%20%C2%B7%20DAX-F2C811?style=flat-square">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white">
  <img alt="React" src="https://img.shields.io/badge/React-TypeScript%20%C2%B7%20Tailwind-61DAFB?style=flat-square&logo=react&logoColor=white">
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-lightgrey?style=flat-square"></a>
</p>

<p align="center">
  <a href="https://tomasz-grzeskowiak.github.io/brickops/"><img src="docs/images/readme/site-home.webp" alt="BrickOps case study website: the conveyor bottleneck in one card" width="860"></a>
</p>

BrickOps follows one fictional strategic project from operating data to a steering committee decision. Around it sits the toolkit
a project assistant in a manufacturing design and implementation department uses every week: an advanced Excel workbook, a Power BI report,
a weekly status report and template, stage gates, RACI, process maps, SharePoint and Power Platform designs, and an AI-assisted admin workflow with a person in the loop.

**Open the case study: [tomasz-grzeskowiak.github.io/brickops](https://tomasz-grzeskowiak.github.io/brickops/)** · **Read the handbook: [brickops/docs](https://tomasz-grzeskowiak.github.io/brickops/docs/)**

> BrickOps is an independent software engineering portfolio project. All organisations, manufacturing scenarios, project records and datasets
> are fictional and created for demonstration purposes. BrickOps is not affiliated with or endorsed by the LEGO Group.

## At a glance

| 22 | 6 | 72 | 20 | 35 | 10 |
| :---: | :---: | :---: | :---: | :---: | :---: |
| fictional projects | sites | risks | Excel sheets | DAX measures | slides to one decision |

One generator (`data/generator/generate.py`, seed 42) and one calculation module feed every file, so a number reads the same in Excel, Power BI, the deck, the status report and the website.

## A look inside

| | |
| --- | --- |
| <img src="docs/images/readme/site-flow-lab.webp" alt="Material Flow Lab"> **Material Flow Lab.** Move the sliders and watch the bottleneck move along the line, with the business case recalculated live. | <img src="docs/images/readme/site-governance.webp" alt="Governance page"> **Governance.** Risk heatmap, a live risk form (the web version of the Power Apps design), stage gates, RACI and the change log. |
| <img src="docs/images/powerbi-executive-overview.png" alt="Power BI Executive Overview"> **Power BI.** Five pages on a star schema with 35 documented DAX measures. | <img src="web/public/images/excel/dashboard.webp" alt="Excel dashboard"> **Excel.** Structured tables, FILTER, SORTBY, LET and XLOOKUP, What-If tables, Scenario Manager, PivotTables with slicers and Power Query. |
| <img src="web/public/images/deck/slide-02.webp" alt="Steering committee deck, executive summary"> **Steering committee deck.** Ten slides from the problem to one decision, as PPTX and PDF. | <img src="docs/images/readme/site-mobile.webp" alt="The website on a phone"> **On a phone.** The whole case study works on a small screen. |

## The case in one paragraph

BrickWorks Manufacturing Group (fictional) expanded Moulding Hall 2 from 32 to 44 injection moulding machines.
Moulding now offers 119.6 boxes per hour. The conveyor that takes the boxes to sorting manages only 104.5 (110 boxes/h design × 95% availability).
The 120-box buffer fills in 7.9 hours, and after that machines stop for 12.6% of their run time.
PRJ-001 replaces the conveyor loop with a 160 boxes/h design, which removes the bottleneck and moves the limit back to moulding (+14.5% throughput).
The expected-case business case is €620k net benefit per year, a 3.0-year payback and an NPV of €2.3M.
In week 50 the project is At Risk: the supplier delivers the drive modules late. The steering committee decides on CR-001, which moves installation by 21 days for €65k.
The full story is in [CASE_STUDY.md](CASE_STUDY.md).

## Deliverables

| Deliverable | Where | What it shows |
| --- | --- | --- |
| Excel workbook | [`analytics/excel/`](analytics/excel/) | 20 sheets: structured tables, dynamic arrays (FILTER, SORTBY, LET, XLOOKUP), What-If data tables, Scenario Manager, PivotTables with slicers, Power Query, rule-based health, KPI and data dictionaries |
| Power BI report | [`analytics/power-bi/`](analytics/power-bi/) | Power BI Project (PBIP/PBIR): star schema, calculated date table, 35 documented DAX measures, five pages, theme |
| Steering committee deck | [`presentations/`](presentations/) | Ten slides leading to one decision (PPTX and PDF) |
| Governance pack | [`governance/`](governance/) | Weekly status report (filled and template), framework, stage gates, RACI, stakeholder map, As-Is/To-Be process maps |
| KPI dictionary | [`docs/KPI_DICTIONARY.md`](docs/KPI_DICTIONARY.md) | Definition, formula and owner of every measure and status rule |
| SharePoint and Power Platform | [`power-platform/`](power-platform/) | Site and list design, four Power Automate flows, a Power Apps register app with Power Fx. Designed, not deployed |
| AI workflow | [`ai-workflow/`](ai-workflow/) | Real runs of a local model on four meeting notes, scored against answers written beforehand, and a validator that checks each draft before a person reviews it |
| Case study website | [`web/`](web/) | React site with the case study, an interactive Material Flow Lab, portfolio and governance views, and downloads |
| Handbook | [`handbook/`](handbook/) | Documentation as code with MkDocs Material: user, administrator and technical guides, and a reference generated from the Power BI model |
| Skills and evidence | [`SKILLS.md`](SKILLS.md) | Each skill with the file, page or test that shows it |

## How it fits together

```mermaid
flowchart LR
    G[data/generator<br/>generate.py, seed 42] --> J[(brickops.json)]
    G --> CSV[(Power BI CSV<br/>star schema)]
    C[calc.py<br/>capacity, business case, risk] --> G
    J --> X[Excel workbook]
    J --> D[Steering committee deck]
    J --> W[Status report and governance docs]
    J --> WEB[Case study website]
    CSV --> PBI[Power BI project]
    C -. reference results .-> T[TypeScript port + tests]
    T --> WEB
    PBI --> H[Handbook]
    W --> H
```

Each output is generated from one synthetic dataset, and each calculation comes from one module (`data/generator/calc.py`).
A KPI or a status therefore means the same thing in Excel, Power BI, the deck, the report and the website. Checks back this up:

- `analytics/excel/verify_workbook.py` compares the values Excel calculated with the Python results, and checks that pivots, slicers, scenarios, data tables and Power Query exist.
- `web/src/lib/calc.test.ts` checks the TypeScript port against reference results from the Python module.
- `ai-workflow/test_validate.py` tests the checks that stand between an AI draft and the registers.
- `handbook/reference.py` compares the Power BI model, the report, the CSV files and the KPI dictionary each time the handbook is built.
- The Power BI model was opened and refreshed in Power BI Desktop 2.154. Its measures were queried and compared with the Excel totals.

## Rebuild everything

Windows with Python 3.12+, Node 22+, and desktop Excel, Word and PowerPoint (needed for the Excel-native features, PDF export and previews).

```powershell
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt

.\.venv\Scripts\python data\generator\generate.py              # dataset + Power BI CSV files
.\.venv\Scripts\python analytics\excel\build_workbook.py       # workbook, step 1 (xlsxwriter)
.\.venv\Scripts\python analytics\excel\enhance_workbook.py     # step 2 in Excel: pivots, slicers, Power Query, scenarios, data tables
.\.venv\Scripts\python analytics\excel\verify_workbook.py
.\.venv\Scripts\python analytics\power-bi\build_powerbi.py     # add --local to point the DataFolder parameter at this folder
.\.venv\Scripts\python presentations\build_deck.py
.\.venv\Scripts\python governance\build_governance.py
.\.venv\Scripts\python tools\export_pdfs.py                    # report and deck to PDF
.\.venv\Scripts\python ai-workflow\validate_extraction.py ai-workflow\examples\2026-12-08_PRJ-001_ai_draft.json
.\.venv\Scripts\python tools\package_downloads.py              # scrubs Office metadata, copies files and previews to web/public
```

## Website

```powershell
cd web
npm ci
npm run dev        # http://localhost:5173
npm test           # calculation tests against the Python reference
npm run build      # static site in web/dist (BASE_PATH=/brickops/ for a GitHub Pages project site)
```

Pages: Home · Case study · Material Flow Lab (sliders, animated line, live business case) · Portfolio · Governance (risk heatmap, live risk form, stage gates, RACI, CR log) · Toolkit (downloads and screenshots) · About.
The site is static and has no tracking. `.github/workflows/deploy-site.yml` lints, tests, builds and publishes it to GitHub Pages on every push to `main` (`dist/404.html` handles client-side routes).

## Handbook

<img src="docs/images/readme/handbook-measure.webp" alt="A generated measure page in the BrickOps Handbook, with the DAX formula and what it is built from" width="860">

The [handbook](https://tomasz-grzeskowiak.github.io/brickops/docs/) is written for three readers: project teams, the project management office and developers.

- **Written** guides are in `handbook/pages/`.
- **Published** pages are the Markdown files in `governance/`, `power-platform/` and other folders. They are converted during the build, not copied.
- **Generated** pages document 35 DAX measures, 11 tables and five report pages. Each measure links to what it is built from, what uses it and where it is shown.

```powershell
.\.venv\Scripts\pip install -r handbook\requirements.txt
.\.venv\Scripts\python -m mkdocs serve -f handbook\mkdocs.yml    # http://127.0.0.1:8000/brickops/docs/
.\.venv\Scripts\python -m pytest handbook
```

The deploy workflow builds it with `--strict`, so a broken link or a KPI described in two ways stops the release.

## Limits, stated plainly

- All data is synthetic. People, sites, suppliers and figures are invented.
- The capacity model is a Level 1 steady-state calculation: no variability, breakdowns or shift patterns. It is labelled as simplified wherever it appears.
- SharePoint, Power Automate and Power Apps are detailed designs, not deployed solutions.
- The AI evaluation is small: four fictional meetings, one local model (`qwen3:8b`), one run each.

## Repository layout

```
data/generator/      dataset generator and calculation module
data/output/         brickops.json (generated)
analytics/excel/     workbook builders, verifier and the workbook
analytics/power-bi/  Power BI project, DAX, Power Query, theme, CSV data
presentations/       deck builder, PPTX and PDF
governance/          framework, report builder, reports, gates, RACI, stakeholders, process maps
power-platform/      SharePoint, Power Automate and Power Apps designs
ai-workflow/         prompts, recorded model runs, validator, evaluation
docs/                KPI dictionary, screenshots
handbook/            documentation site (MkDocs Material), page generator and tests
tools/               packaging, PDF export, metadata scrubbing
web/                 case study website (React, TypeScript, Tailwind, Recharts)
```

## License

Code under the [MIT License](LICENSE). The dataset is synthetic and may be reused freely.

## Credits

**Author: Tomasz Grześkowiak** · [Portfolio](https://tomasz-grzeskowiak.github.io/) ([this project in my portfolio](https://tomasz-grzeskowiak.github.io/#/project/brickops)) · [LinkedIn](https://www.linkedin.com/in/tomasz-grzeskowiak)<br>Concept, analysis, design and code, with AI support in coding.
