# BrickOps · Project Support Kit for Manufacturing Projects

BrickOps follows one fictional strategic project from operating data to a steering committee decision. Around it sits the toolkit
a project assistant in a manufacturing design and implementation department uses every week: an advanced Excel workbook, a Power BI report,
a weekly status report and template, stage gates, RACI, process maps, SharePoint and Power Platform designs, and an AI-assisted admin workflow with a person in the loop.

**Case study website:** https://tomasz-grzeskowiak.github.io/brickops/

> BrickOps is an independent software engineering portfolio project. All organisations, manufacturing scenarios, project records and datasets
> are fictional and created for demonstration purposes. BrickOps is not affiliated with or endorsed by the LEGO Group.

![Power BI Executive Overview](docs/images/powerbi-executive-overview.png)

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
| AI workflow | [`ai-workflow/`](ai-workflow/) | Prompt templates, an example meeting, and a validator that checks the AI draft against project data before a person reviews it |
| Case study website | [`web/`](web/) | React site with the case study, an interactive Material Flow Lab, portfolio and governance views, and downloads |
| Role alignment | [`LEGO_ROLE_ALIGNMENT.md`](LEGO_ROLE_ALIGNMENT.md) | Which deliverable answers which requirement of the student worker role |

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
```

Each output is generated from one synthetic dataset, and each calculation comes from one module (`data/generator/calc.py`).
A KPI or a status therefore means the same thing in Excel, Power BI, the deck, the report and the website. Checks back this up:

- `analytics/excel/verify_workbook.py` compares the values Excel calculated with the Python results, and checks that pivots, slicers, scenarios, data tables and Power Query exist.
- `web/src/lib/calc.test.ts` checks the TypeScript port against reference results from the Python module.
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
The site is static and has no tracking. `.github/workflows/deploy-site.yml` lints, tests, builds and publishes it to GitHub Pages on every push to `main` (`dist/404.html` handles client-side routes). `web/vercel.json` is there for a Vercel deploy instead.

## Limits, stated plainly

- All data is synthetic. People, sites, suppliers and figures are invented.
- The capacity model is a Level 1 steady-state calculation: no variability, breakdowns or shift patterns. It is labelled as simplified wherever it appears.
- SharePoint, Power Automate and Power Apps are detailed designs, not deployed solutions.
- The AI example shows the format of the workflow. The JSON draft is illustrative, not a recorded model run.

## Repository layout

```
data/generator/      dataset generator and calculation module
data/output/         brickops.json (generated)
analytics/excel/     workbook builders, verifier and the workbook
analytics/power-bi/  Power BI project, DAX, Power Query, theme, CSV data
presentations/       deck builder, PPTX and PDF
governance/          framework, report builder, reports, gates, RACI, stakeholders, process maps
power-platform/      SharePoint, Power Automate and Power Apps designs
ai-workflow/         prompts, example, validator
docs/                KPI dictionary, screenshots
tools/               packaging, PDF export, metadata scrubbing
web/                 case study website (React, TypeScript, Tailwind, Recharts)
```

## License

Code under the [MIT License](LICENSE). The dataset is synthetic and may be reused freely.
