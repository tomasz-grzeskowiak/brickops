# How this handbook is built

The handbook is a static site made with MkDocs and the Material theme. It lives in `handbook/` and is published with the case study website.

## Three kinds of pages

| Kind | Source | Examples |
| --- | --- | --- |
| Written | `handbook/pages/` | The user guide, this page |
| Published | Markdown files elsewhere in the repository | [Governance framework](../admin/governance.md), [SharePoint site](../admin/sharepoint.md) |
| Generated | The Power BI project and the dataset | [Measures](../reference/measures/index.md), [Tables and columns](../reference/tables.md) |

```mermaid
flowchart LR
    W[Written pages] --> B[MkDocs build]
    R[Repository Markdown] -->|publish.py| B
    P[Power BI model<br/>and report] -->|reference.py| B
    D[(Dataset)] -->|reference.py| B
    B --> S[Static site]
```

Nothing is copied. A published or generated page exists only during the build, so it cannot become outdated in the repository.
The eye icon at the top of a page opens its real source on GitHub.

## What the scripts do

- **`publish.py`** lists which repository files become pages. It adjusts the Markdown to the dialect MkDocs uses, and points relative links to the handbook page or to GitHub.
- **`reference.py`** reads `model.bim` and the report definition. It writes the measure, table, data model and report pages, and links each measure to the measures, columns and report pages that use it.
- **`hooks.py`** connects both to MkDocs. It also fills in values such as the number of active projects in the written pages.

## Add a page

1. Create a Markdown file in `handbook/pages/`.
2. Add it to `nav` in `handbook/mkdocs.yml`.

To publish a Markdown file that already exists in the repository, add it to `PUBLISHED` in `publish.py` and to `nav`.

## Build and publish

```powershell
.\.venv\Scripts\python -m pytest handbook
.\.venv\Scripts\python -m mkdocs build --strict -f handbook\mkdocs.yml
```

With `--strict`, a broken link or a [contradiction between the sources](checks.md) stops the build.
GitHub Actions runs both commands on every push to `main` that changes a source, and publishes the result only if they pass.

The fonts are in the repository, and the diagram library is downloaded during the build. Both are served from this site, so a visitor's browser does not load anything from other services.
