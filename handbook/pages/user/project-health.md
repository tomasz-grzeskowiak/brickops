# Read project health

Health is calculated from your data. Nobody picks a colour, so two projects with the same facts always get the same status.

## Find out why a project has its status

Check these questions in order and stop at the first yes.

1. **Is the project Closed, Cancelled or On Hold?** Health is *Not applicable*.
2. **Is the forecast at least 10% over budget, has the planned end date passed, or is a milestone more than 30 days overdue?** Health is *Critical*.
3. **Is any milestone overdue?** Health is *Delayed*.
4. **Is the forecast at least 3% over budget, or is a critical risk open?** Health is *At Risk*.
5. **None of these?** Health is *On Track*.

In the workbook, the `Projects` sheet shows the result in the *Rule health* column.

## Projects that need attention now

{{ attention_projects }} of {{ active_projects }} active projects need attention in the snapshot from {{ as_of }}.

{{ attention_table }}

## If the status looks wrong

1. Check the input first: the forecast, the planned dates, the actual dates and the open risks.
2. Correct the input and the status follows.
3. If the input is right and you still disagree, explain it in the weekly report. You cannot override the calculated value.
4. If the rule itself gives the wrong answer, ask the project management office to [change the rule](../admin/change-a-rule.md) for everybody.

!!! tip "Report health and dimension colours are different things"
    The weekly report also has a green, amber or red status for schedule, budget, scope, risks and resources. You set those, with one sentence each. Overall health comes from the rule.
