# Change a rule

A rule is used in several files. Change it in all of them, or the workbook, the report and the website will disagree.
This page lists every place, in the order to change them.

## Health thresholds

The limits are 10% and 3% over budget, and 30 days overdue.

| Where | What to change |
| --- | --- |
| `data/generator/generate.py` | The *Health* section. This value feeds Power BI, the website, the deck and the report |
| `analytics/excel/build_workbook.py` | The `Config` sheet values `CriticalOverrun`, `AtRiskOverrun` and `CriticalDaysLate`, and the *Project health* row of the KPI dictionary sheet |
| `governance/build_governance.py` | The guidance text in the report template |
| `docs/KPI_DICTIONARY.md` | The *Status rules* table |
| `governance/README.md` | The *Project health* table |
| `handbook/pages/user/` | *Read project health* and *Write the weekly report* |

Then [rebuild the files](../tech/rebuild.md). `verify_workbook.py` fails if the workbook and the dataset give a project different health.

## Risk rating bands

| Where | What to change |
| --- | --- |
| `data/generator/calc.py` | `RISK_BANDS` |
| `web/src/lib/calc.ts` | `riskRating` |
| `analytics/excel/build_workbook.py` | `tblRiskBands`, and the *Risk rating* row of the KPI dictionary sheet |
| `power-platform/POWER_APPS_DESIGN.md` | The live score formula |
| `docs/KPI_DICTIONARY.md` and `governance/README.md` | The written rule |

The website tests compare `calc.ts` with the Python bands. The matrix in this handbook is drawn from `RISK_BANDS`, so it updates itself.

## Approval limits for change requests

| Where | What to change |
| --- | --- |
| `governance/README.md` | The *Change control* table. This is the rule the others follow |
| `web/src/pages/Governance.tsx` | `approvalLevel` |
| `power-platform/POWER_AUTOMATE_FLOWS.md` | The routing in flow 2 |
| `power-platform/POWER_APPS_DESIGN.md` | The approval route formula |
| `governance/PROCESS_MAPS.md` | The To-Be map for change requests |
| `handbook/pages/user/` | *Raise a change request* |

No test covers these limits, so check each file by hand. Once the flows are built, the limits belong in one `Config` list.

## A KPI definition

| Where | What to change |
| --- | --- |
| `analytics/power-bi/build_powerbi.py` | The entry in `MEASURES`: formula, format and description |
| `docs/KPI_DICTIONARY.md` | The same description and format |

Run `build_powerbi.py` afterwards. The handbook build stops if the two descriptions are not identical.
