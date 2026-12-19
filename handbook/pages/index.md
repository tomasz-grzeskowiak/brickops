---
title: Home
hide: [toc]
---

# BrickOps Handbook

BrickOps is a support kit for manufacturing projects: an Excel workbook, a Power BI report, a weekly status report, governance rules and designs for SharePoint and the Power Platform.
One synthetic dataset feeds all of it, so a number or a status means the same thing everywhere.

This handbook is the documentation of the BrickOps project. It explains how to use the kit, how to run it and how it is built.

[Open the BrickOps website](https://tomasz-grzeskowiak.github.io/brickops/){ .md-button .md-button--primary }
[View the code on GitHub](https://github.com/tomasz-grzeskowiak/brickops){ .md-button }

## See it in two minutes

1. **From a chart to its data.** Open the [Executive Overview report page](reference/report-pages.md#executive), choose *Budget Variance %* and follow *Built from* until you reach a column.
2. **A process, before and after.** Compare the two [material flow diagrams](admin/process-maps.md#3-material-flow-moulding-hall-2-prj-001) and see where the bottleneck goes.
3. **How the site builds itself.** Read [how this handbook is built](tech/handbook.md) from written, published and generated pages.

## Find your guide

<div class="grid cards" markdown>

- :material-clipboard-text-outline: **User guide**

    For project managers and project assistants. What to do each week, how to score a risk, when a change needs approval.

    [Start with your week](user/index.md)

- :material-tune-variant: **Administrator guide**

    For the project management office. The rules, the processes, the Microsoft 365 designs and how to change a threshold.

    [Run the framework](admin/index.md)

- :material-code-braces: **Technical guide**

    For developers and analysts. The data pipeline, the capacity model, the checks and how to rebuild every file.

    [See how it fits together](tech/index.md)

- :material-book-open-variant: **Reference**

    {{ measures }} DAX measures, {{ tables }} tables and {{ report_pages }} report pages, generated from the Power BI project.

    [Look something up](reference/index.md)

</div>

## What is real and what is fictional

| Kind | What it covers |
| --- | --- |
| **Working files** | The Excel workbook, the Power BI project, the status report, the steering committee deck and the [case study website](https://tomasz-grzeskowiak.github.io/brickops/) |
| **Designs, not deployed** | The SharePoint site, the Power Automate flows and the Power Apps register. They are specified in detail, but they need a Microsoft 365 tenant to run |
| **Fictional** | BrickWorks Manufacturing Group, its people, suppliers, projects and figures. The data is a snapshot from {{ as_of }} |

New here? Read the [PRJ-001 case study](prj-001/case-study.md) first. It follows one project from a production problem to a steering committee decision.
