# Questions and answers

## Status and numbers

**Why is my project At Risk when the forecast is fine?**
An open critical risk (score 20 to 25) is enough. See [Read project health](project-health.md).

**Why does a project have no health status?**
It is Closed, Cancelled or On Hold, so the rule does not apply.

**My approved change is not in the forecast.**
The forecast is an input. Update it after the approval, and the variance follows.

**Where do I find the exact definition of a KPI?**
In the [KPI dictionary](../reference/kpi-dictionary.md). For the formula behind it, open the [measure](../reference/measures/index.md).

## Power BI

**The report opens without data.**
A Power BI Project is saved without data. Choose **Home → Refresh**.

**The refresh cannot find the files.**
The `DataFolder` parameter points to another folder. Change it in **Transform data → Manage parameters**, or follow the steps on the [Power BI package](../tech/power-bi.md) page.

**Why do I get a strange total when I add up snapshots?**
Snapshot values are running totals per week. Use the [Trends measures](../reference/measures/trends.md), which take the last snapshot in the period.

## Excel

**Which cells can I change?**
The yellow ones. Everything else is calculated.

**Where can I change the health thresholds?**
On the `Config` sheet. This changes your copy only. To change the rule for everyone, see [Change a rule](../admin/change-a-rule.md).
