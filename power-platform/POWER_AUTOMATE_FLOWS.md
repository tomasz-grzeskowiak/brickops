# Power Automate flow designs

> **Status: designed, not deployed.** Each flow is specified to the level of triggers, conditions and actions,
> so it can be built in Power Automate with the standard SharePoint, Outlook, Teams and Approvals connectors (no premium connectors).

## Flow 1 — Weekly status report reminder

| | |
| --- | --- |
| Trigger | Recurrence: every Wednesday 09:00 (site time zone) |
| Reads | `Projects` list (Phase not in Closed, Cancelled, On Hold) and `Project Documents` (Document type = Status report, Reporting week = current week) |
| Logic | For each active project without a status report for the current ISO week → send a reminder |
| Actions | Teams chat message to the project manager with a link to the template and the project's open actions (count) |
| Thursday 12:30 | Second run: list of missing reports sent to the PMO mailbox |

```mermaid
flowchart LR
    T((Wed 09:00)) --> A[Get active projects]
    A --> B[Get status reports<br/>for this week]
    B --> C{Report<br/>exists?}
    C -- no --> D[Teams message to PM<br/>template + open actions]
    C -- yes --> E[Skip]
```

Power Automate expressions have no ISO-week format, so a Compose step calculates the reporting week (the ISO week is the week that contains Thursday):

```
Compose ISO week:
  dayOfWeek(utcNow()) → d (0 = Sunday)
  thursday = addDays(utcNow(), sub(4, if(equals(d,0),7,d)))
  week     = add(div(sub(dayOfYear(thursday),1),7),1)
  result   = concat(formatDateTime(thursday,'yyyy'),'-W',if(less(week,10),'0',''),week)
```

## Flow 2 — Change request approval

| | |
| --- | --- |
| Trigger | When an item is modified in `Change Requests` and Status changed to *Submitted* (trigger condition on the status column) |
| Routing | Cost < €25k and days < 10 → project manager · cost < €100k and days < 30 → sponsor · otherwise → steering committee (PMO adds it to the agenda) |
| Actions | *Start and wait for an approval* (Approve/Reject, with comments) → update Status, Decision date, Approver and Rationale → notify the requester |
| Timeout | Reminder after 3 working days; escalation to the PMO after 7 |
| Audit | Approval history stays in the Approvals centre. The list keeps the final decision. |

```mermaid
flowchart TB
    T((CR status = Submitted)) --> R{Impact}
    R -- small --> PM[Approval: PM]
    R -- medium --> SP[Approval: Sponsor]
    R -- large --> SC[Add to steering<br/>committee agenda]
    PM & SP --> U[Update CR: status,<br/>decision date, approver]
    U --> N[Notify requester<br/>+ post in project channel]
```

## Flow 3 — Critical risk escalation

| | |
| --- | --- |
| Trigger | When an item is created or modified in `Risks` and Score ≥ 20 and Status is not Closed |
| Guard | Runs only if `Escalated on` is empty, so the sponsor is not e-mailed on every edit |
| Actions | E-mail the sponsor and the project manager with title, score, owner and mitigation. Set `Escalated on` = today. Create an action "Review critical risk RSK-xxx" due in 2 working days |
| Weekly | Friday digest of all open critical risks to the portfolio manager |

## Flow 4 — Overdue actions digest (optional)

Every Monday 08:00, group open actions with a due date in the past by owner, and send each owner one Teams message with their list.
One message per person is easier to read than one per action.

## Build notes

* Use a service account or a team-owned connection, so the flows keep running when someone leaves.
* Keep the routing thresholds in a `Config` list, not in the flow, so the PMO can change them without editing the flow.
* Error handling: a *Configure run after → has failed* branch posts to a PMO channel.

*Fictional organisation. BrickOps is not affiliated with or endorsed by the LEGO Group.*
