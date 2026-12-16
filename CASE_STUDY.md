# Case study: PRJ-001 Automated Conveyor Upgrade

*Fictional company, synthetic data, status as of 11 December 2026 (reporting week 2026-W50). The interactive version is on the case study website.*

## 1. Context

BrickWorks Manufacturing Group runs injection moulding at its Central Europe Manufacturing Center.
In Moulding Hall 2, each machine produces 8 elements per 12-second cycle. Elements are collected in boxes of 800, and a conveyor carries the boxes to sorting, then on to buffer storage and packaging.
If transport cannot take a full box away, the machine has nowhere to put the next one and stops (it is *blocked*).

In 2026, project PRJ-002 expanded the hall from 32 to 44 machines. Nobody resized the conveyor.

## 2. Evidence

Twelve months of equipment data show the effect (website, step 2; Power BI page *Equipment & Material Handling*):

- From August, moulding offers more boxes than conveyor CEM-CNV-02 transports.
- The conveyor runs at its practical ceiling, and blocked machine hours appear for the first time.

## 3. Root cause

The hall is a serial line, so its throughput equals the smallest effective capacity (design capacity × availability).

| Stage | Design (boxes/h) | Availability | Effective (boxes/h) |
| --- | --- | --- | --- |
| Moulding output (44 machines, 92% availability, 1.5% scrap) | — | — | 119.6 |
| Conveyor transport | 110 | 95% | **104.5 ← bottleneck** |
| Sorting | 150 | 94% | 141.0 |
| Buffer and packaging | 160 | 96% | 153.6 |

Shortfall: 15.1 boxes/h. The 120-box buffer in front of the conveyor fills in 7.9 hours. After that, 12.6% of moulding run time is lost.

## 4. Options (Planning Gate, March 2026)

| Option | Investment | Annual cost | Result |
| --- | --- | --- | --- |
| Do nothing | €0 | €0 | 104.5 boxes/h, machines blocked about 1/8 of run time |
| Interim manual transport (forklift shuttle) | €40k | €310k | Recovers output only while operators and forklifts are available; adds traffic in the hall |
| **New conveyor loop, 160 boxes/h × 97%** | **€1.85M** | **€60k** | 155.2 boxes/h effective: the limit moves back to moulding |

Decision DEC-001 (20 March 2026, sponsor Selma Moreau): proceed with the new conveyor loop.

## 5. Business case

The project recovers 15.1 boxes/h, valued at the contribution margin per box, minus the conveyor's extra operating cost. Ten-year life, 8% discount rate.

| Scenario | Hours/year | € per box | Net annual benefit | Payback | NPV |
| --- | --- | --- | --- | --- | --- |
| Conservative | 5,000 | 5.50 | €340,756 | 5.4 years | €436,500 |
| **Expected** | 6,000 | 7.50 | **€620,328** | **3.0 years** | **€2,312,451** |
| Optimistic | 6,800 | 9.00 | €875,246 | 2.1 years | €4,022,972 |

All three scenarios have a positive NPV. Values are hypothetical planning assumptions.

## 6. Delivery status, week 50

- Phase Implementation, 72% complete. Five of eight milestones done, including factory acceptance test. The Implementation Gate is in progress.
- Budget €1.85M, actual cost €1.67M, forecast at completion €1.92M (+4%, including approved CR-002). Health: **At Risk**, because the forecast is 4% over budget and a critical risk is open.

## 7. The risk that became an issue

RSK-001 *Conveyor module delivery delayed by supplier* has been rated Critical (4 × 5 = 20) for months.
On 27 November the supplier confirmed the drive modules will not arrive before week 2 of 2027 (ISS-001).
The installation window of 14–20 December, during the Christmas slowdown, is lost.

## 8. Decision required: CR-001

*Extend the installation window by three weeks:* +€65,000 from contingency and +21 days.

- **If approved:** installation takes two January weekend windows. The buffer stays full during cut-over and the throughput target does not change.
- **If rejected:** installation overlaps the production peak. RSK-002 (installation window vs peak) and RSK-004 (cut-over disruption) rise, and output may be lost.

Next steps: confirm the delivery date in writing (ACT-053), re-plan the installation windows with production planning (ACT-054), prepare the steering committee decision (ACT-055), and update the business case with the revised schedule (ACT-056, overdue).

## 9. What would come next

- A Level 2 time-based simulation, with breakdowns and shift patterns, to size the buffer and the accumulation zone.
- Real data feeds: SharePoint lists and a cost export instead of synthetic CSV files. The Power Query steps and DAX measures stay the same.
- Lessons learned: the mitigation for RSK-001 (penalty clause, second source) was planned but not in place when the order was placed. Add "mitigations for critical supplier risks agreed before the purchase order" to the Design Gate criteria.

---

*BrickOps is an independent portfolio project. BrickWorks, its people and its projects are fictional. BrickOps is not affiliated with or endorsed by the LEGO Group.*
