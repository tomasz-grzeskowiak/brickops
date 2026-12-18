# Administrator guide

This guide is for the project management office (PMO), which owns the rules and the reporting cycle.

## What you look after

| Area | Page |
| --- | --- |
| The reporting cycle, status rules, change control and escalation | [Governance framework](governance.md) |
| How reporting and change approval work today and how they should work | [Process maps](process-maps.md) |
| Thresholds, approval limits and KPI definitions | [Change a rule](change-a-rule.md) |
| The project site, its lists and permissions | [SharePoint site](sharepoint.md) |
| Reminders, approvals and escalations | [Power Automate flows](flows.md) |
| The register app and its forms | [Power Apps register](power-apps.md) |

## Your week

| When | What |
| --- | --- |
| Thursday 12:00 | Weekly status reports are due in the PMO library |
| Thursday 12:30 | Check which reports are missing. In the design, a flow sends you this list |
| Thursday 14:00 | Refresh the portfolio dashboard and list the exceptions |
| Friday | Portfolio review, only for projects that need attention |

## Build the Microsoft 365 part

The three designs depend on each other, so build them in this order:

1. **[SharePoint](sharepoint.md).** Create the lists and the document library first. Everything else reads from them.
2. **[Power Apps](power-apps.md).** Build the register forms on top of the lists.
3. **[Power Automate](flows.md).** Add the flows once the lists and their status columns are final.
4. **Power BI.** Replace the CSV source with the SharePoint lists. The measures stay the same.

Building and testing needs a work or school account. The designs use standard connectors only.
