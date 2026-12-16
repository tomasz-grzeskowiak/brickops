# Prompt: draft the steering committee summary

The weekly report has one free-text section: the 3–5 sentence summary. Everything else comes from the data model.
This prompt drafts that section from the numbers. The project manager edits and owns the final text.

---

**Instructions**

Write the "Summary for the steering committee" of a weekly project status report.

* 3–5 sentences, plain English, no adjectives like "great" or "unfortunately".
* Order: what changed since last week → what it means for schedule, cost or benefit → what the committee must decide.
* Use only the facts below. Every number in your text must appear in the facts. Do not round differently.
* If a decision is needed, end with one sentence that starts with "Decision required:".
* Do not mention the status colour; the report already shows it.

**Facts (generated from the data model, not typed)**

```
project: {{project_id}} {{project_name}} | phase: {{phase}} | progress: {{progress}}
health: {{health}} because {{health_reasons}}
budget: {{budget}} | actual: {{actual_cost}} | forecast: {{forecast}} ({{variance_pct}})
last completed milestone: {{last_milestone}} on {{last_milestone_date}}
next milestone: {{next_milestone}} planned {{next_milestone_date}}
new or changed issues: {{issues}}
open critical risks: {{critical_risks}}
change requests waiting for decision: {{pending_crs}}
benefit: {{benefit_statement}}
```
