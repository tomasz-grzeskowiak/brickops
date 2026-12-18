# How it fits together

Every file in BrickOps comes from one dataset and one calculation module. That is the main design decision: a number is calculated once and reused, so it cannot differ between Excel, Power BI, the deck and the website.

```mermaid
flowchart LR
    C[calc.py<br/>rules and models] --> G[generate.py<br/>seed 42]
    G --> J[(brickops.json)]
    G --> CSV[(CSV star schema)]
    J --> X[Excel workbook]
    J --> D[Deck and status report]
    J --> W[Case study website]
    CSV --> P[Power BI project]
    P --> H[This handbook]
    J --> H
```

## The parts

| Part | Built by | Reads |
| --- | --- | --- |
| Dataset | `data/generator/generate.py` | Nothing. The seed makes it repeatable |
| Excel workbook | `build_workbook.py`, then `enhance_workbook.py` in Excel | `brickops.json` |
| Power BI project | `build_powerbi.py` and `build_report.py` | CSV files |
| Steering committee deck | `presentations/build_deck.py` | `brickops.json` |
| Status report, template, RACI, gates, stakeholders | `governance/build_governance.py` | `brickops.json` |
| Website | Vite, React and TypeScript in `web/` | A reduced copy of `brickops.json` |
| Handbook | MkDocs in `handbook/` | The Power BI project, the dataset and the repository's Markdown files |

## Decisions worth knowing

**Files are generated, not edited.** A change goes into a script, so it can be reviewed as a text diff and repeated. The cost is that manual edits in Power BI Desktop or Word are lost at the next build.

**The calculation exists twice.** The website needs the capacity model in the browser, so `web/src/lib/calc.ts` is a port of `calc.py`. Tests compare the port with results from Python.

**Health is stored, not recalculated, in Power BI.** The model reads the health that the generator calculated. The workbook recalculates it with formulas, and a check compares the two.

**The report is stored as text.** The Power BI Project format keeps the model and every visual as JSON, which makes diffs readable and lets this handbook document the report.

## Where to go next

- [Rebuild the files](rebuild.md) if you want to run it.
- [Capacity model](capacity-model.md) for the engineering behind the case study.
- [Checks](checks.md) to see what is tested and what is not.
- [How this handbook is built](handbook.md) for the documentation pipeline.
