# Checks

The kit promises that a number is the same everywhere. These checks test that promise.

| Check | What it compares | Runs |
| --- | --- | --- |
| `analytics/excel/verify_workbook.py` | Values calculated by Excel against Python, rule health against the dataset, and whether pivots, slicers and Power Query exist | By hand, after a rebuild |
| `web/src/lib/calc.test.ts` | The TypeScript capacity model, business case and risk bands against Python results | On every deploy |
| `ai-workflow/validate_extraction.py` | An AI draft against the people, actions and risks in the dataset | By hand, for each draft |
| `handbook/reference.py` | The semantic model, the report, the CSV files and the KPI dictionary against each other | On every deploy |
| `handbook/tests/` | The code that converts and generates handbook pages | On every deploy |

## What the handbook build checks

The build reads the Power BI project to write the reference pages, so it can also check it. It stops when:

- a measure has no description, or a table has none;
- a measure or a visual uses a measure or column that does not exist;
- the KPI dictionary misses a measure, or describes it differently;
- the columns of a CSV file differ from the semantic model;
- a link or a heading anchor in the handbook leads nowhere.

## What is not checked automatically

- **The approval limits for change requests.** They are written in six places. See [Change a rule](../admin/change-a-rule.md).
- **The Power BI report on screen.** It was opened, refreshed and checked by hand in Power BI Desktop 2.154.
- **The Microsoft 365 designs.** They have not been deployed, so the formulas and flows have not run in a tenant.
