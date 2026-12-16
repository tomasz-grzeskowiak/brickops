# KPI dictionary

One definition per KPI, used in the Excel workbook, the Power BI model (`_Measures`), the weekly report and the web app.
Measure names below are the Power BI names; `analytics/power-bi/measures.dax` has the DAX.

## Status rules

| Rule | Definition |
|---|---|
| Active project | Phase is not Closed, Cancelled or On Hold |
| Health: Critical | Active and (forecast ≥ 10% over budget, or planned end date passed, or a milestone > 30 days overdue) |
| Health: Delayed | Active and at least one overdue milestone |
| Health: At Risk | Active and (forecast ≥ 3% over budget, or an open critical risk) |
| Health: On Track | Active and none of the above |
| Milestone status | Completed if it has an actual date; Overdue if the planned date is before the data date; else Upcoming. Cancelled for cancelled projects |
| Risk rating | Score = likelihood × impact: Low 1–4, Medium 5–11, High 12–19, Critical 20–25 |
| Open risk | Status Open or Mitigating |
| Overdue action | Status Open and due date before the data date |

## Measures

### Portfolio

| KPI | Definition | Format |
|---|---|---|
| Projects | Number of projects in the current filter context. | `0` |
| Active Projects | Projects that are not Closed, Cancelled or On Hold (KPI dictionary). | `0` |
| Projects Needing Attention | Projects with health Critical, Delayed or At Risk. | `0` |
| Critical Projects | Projects with health Critical. | `0` |

### Finance

| KPI | Definition | Format |
|---|---|---|
| Approved Budget | Sum of approved project budgets. | `€#,0` |
| Forecast at Completion | Actual cost + estimate to complete. | `€#,0` |
| Actual Cost | Sum of cost transactions in the filter context (time-aware). | `€#,0` |
| Actual Cost to Date | Cumulative actual cost up to the last date in context. | `€#,0` |
| Budget Variance | Approved budget minus FAC. Negative = forecast overrun. | `€#,0;-€#,0` |
| Budget Variance % | Variance relative to budget; blank when budget is 0. | `0.0%;-0.0%` |
| Spent % | Actual cost (all time) / approved budget. | `0.0%` |

### Schedule

| KPI | Definition | Format |
|---|---|---|
| Milestones | Number of milestones. | `0` |
| Milestones Completed | Milestones with an actual date. | `0` |
| Milestones Overdue | Planned date passed, not completed. | `0` |
| Milestone Completion % | Completed / applicable (not cancelled) milestones. | `0.0%` |
| On-Time Milestone % | Milestones completed on or before the planned date / completed milestones. | `0.0%` |
| Average Days Late | Average delay of completed and overdue milestones (negative = early). | `0.0` |

### Governance

| KPI | Definition | Format |
|---|---|---|
| Open Risks | Risks with status Open or Mitigating. | `0` |
| Open Critical Risks | Open risks with score 20-25. | `0` |
| Average Open Risk Score | Mean likelihood x impact of open risks. | `0.0` |
| Open Issues | Issues not yet resolved. | `0` |
| Change Requests | Number of change requests. | `0` |
| Pending Change Requests | Change requests waiting for a decision. | `0` |
| Average Approval Lead Time (days) | Calendar days between submission and decision (decided requests only). | `0.0` |
| Change Request Cost Impact | Cost impact of approved and implemented change requests. | `€#,0` |

### Equipment

| KPI | Definition | Format |
|---|---|---|
| Planned Hours | Planned production hours. | `#,0` |
| Run Hours | Hours the equipment was running. | `#,0` |
| Availability % | Run hours / planned hours. | `0.0%` |
| Capacity Utilisation % | Output / design output. Compare within one equipment type (units differ between types). | `0.0%` |
| Unplanned Downtime Hours | Unplanned stop hours. | `#,0` |
| Blocked Hours | Hours moulding could not unload because transport was full. | `#,0` |
| Reject Rate % | Rejected / produced units. | `0.00%` |

### Trends

| KPI | Definition | Format |
|---|---|---|
| Snapshot Actual Cost | Semi-additive: actual cost to date at the last weekly snapshot in context. | `€#,0` |
| Snapshot Open Critical Risks | Open critical risks at the last weekly snapshot in context. | `0` |
| Snapshot Overdue Milestones | Overdue milestones at the last weekly snapshot in context. | `0` |

## Material flow and business case

| KPI | Definition |
|---|---|
| Good elements per hour | machines × cavities × 3600 / cycle time (s) × availability × (1 − scrap rate) |
| Moulding output (boxes/h) | good elements per hour ÷ 800 elements per box |
| Effective stage capacity | design capacity × availability |
| Throughput | minimum of moulding output and every stage's effective capacity |
| Bottleneck | the stage with the lowest effective capacity, if it is below moulding output |
| Shortfall | moulding output − throughput |
| Hours until buffer full | buffer size (boxes) ÷ shortfall |
| Net annual benefit | recovered boxes/h × operating hours × contribution per box + other savings − additional opex |
| Simple payback | investment ÷ net annual benefit (not applicable when the benefit is ≤ 0) |
| NPV | Σ net annual benefit ÷ (1 + r)^t for t = 1…lifetime − investment |

_All data is fictional. BrickOps is not affiliated with or endorsed by the LEGO Group._
