# SharePoint project site design

> **Status: designed, not deployed.** This is a specification ready to build in a Microsoft 365 tenant.
> Lists and columns match the BrickOps dataset, so the Excel and Power BI models can switch from CSV to SharePoint without changes to the measures.

## Goal

The MD&I project teams need one place for project documents and registers. It should replace e-mail attachments and personal Excel files.
Three rules:

1. **Metadata, not folders.** A document is found by project, document type and phase, not by remembering a folder path.
2. **Registers are lists.** Risks, issues, actions and change requests are SharePoint lists that Power BI and Power Automate can read.
3. **One site per department, not per project.** Projects are a metadata value. A new project gets no new site, so the portfolio view keeps working.

## Site structure: "MD&I Projects" (communication site)

| Page / area | Content |
| --- | --- |
| Home | Portfolio dashboard (embedded Power BI), news, links to templates |
| Projects | `Projects` list as a gallery, filtered views per site and phase |
| Documents | `Project Documents` library with metadata views |
| Registers | Views of Risks, Issues, Actions, Change Requests |
| Templates | Weekly status report, CR form, stage gate record, meeting minutes |
| How we work | Governance framework, RACI guide, KPI dictionary |

## Library: Project Documents

| Column | Type | Values / rule |
| --- | --- | --- |
| Project | Lookup → Projects | required |
| Document type | Choice | Charter, Business case, Specification, Drawing, Meeting minutes, Status report, Gate record, Change request, Test protocol (FAT/SAT), Handover |
| Phase | Choice | Initiation, Planning, Design, Procurement, Implementation, Validation, Handover, Closed |
| Status | Choice | Draft, In review, Approved, Superseded |
| Owner | Person | required |
| Reporting week | Text | `YYYY-Www`, only for status reports |
| Confidentiality | Choice | Internal, Restricted |

Views: *My drafts*, *Status reports by week*, *Gate records*, *Approved specifications*. Versioning: major and minor, 50 major versions.
Content approval is on for Charter, Business case and Gate record.

Naming convention for files: `PRJ-001_StatusReport_2026-W50.docx`, `PRJ-001_GateRecord_Design.docx`.
Metadata is the main way to find a file. The file name only helps outside SharePoint.

## Lists

| List | Key columns (match the dataset) |
| --- | --- |
| Projects | ProjectID, Name, Site, Category, Priority, Phase, Health (calculated in Power BI, written back by flow), Project manager, Sponsor, Start, Planned end, Budget, Forecast |
| Risks | RiskID, Project, Title, Category, Cause, Consequence, Likelihood (1–5), Impact (1–5), Score (calculated `=[Likelihood]*[Impact]`), Rating (calculated), Owner, Status, Mitigation, Review date |
| Issues | IssueID, Project, Title, Root cause, Severity, Status, Raised, Target date, Owner |
| Actions | ActionID, Project, Title, Source (Meeting, Issue, Change request, Stage gate, Risk), Owner, Due date, Status, Completed |
| Change Requests | CRID, Project, Type, Title, Description, Cost impact, Schedule impact (days), Status, Requested by, Submitted, Decision date, Approver, Rationale |
| Milestones | Project, Name, Is gate, Planned, Forecast, Actual |

Column formatting: Rating and Health show the semantic colours (green #16A34A, amber #D97706, red #DC2626).
Overdue actions are highlighted with a JSON view format.

## Permissions

| Group | Rights |
| --- | --- |
| MD&I Owners (PMO) | Full control |
| MD&I Members (project managers, engineers, assistants) | Edit |
| MD&I Visitors (factory management, finance) | Read |
| External suppliers | No access. Documents are shared through a separate supplier channel. |

## Power BI connection

Replace `Csv.Document(File.Contents(...))` in each Power Query script with `SharePoint.Tables(siteUrl, [Implementation = "2.0"])`.
Keep the same column names and types. The relationships and measures stay unchanged.

*Fictional organisation. BrickOps is not affiliated with or endorsed by the LEGO Group.*
