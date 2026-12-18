# Power Apps design: Project Register app

> **Status: designed, not deployed.** A canvas app specification on top of the SharePoint lists in
> [SHAREPOINT_DESIGN.md](SHAREPOINT_DESIGN.md). A working web version of the same screens is in the BrickOps case-study site (Governance page).
> It shows the interaction without needing a Microsoft 365 tenant.

## Users and jobs

| User | Job to be done |
| --- | --- |
| Project assistant | Log risks, issues and actions after a meeting in under two minutes, also from a tablet on the shop floor |
| Project manager | Raise a change request with its impact; see what is waiting for them |
| Sponsor | See the critical risks and pending decisions of their projects |

## Screens

| Screen | Content | Main controls |
| --- | --- | --- |
| Home | My projects (gallery with health colour), counters: my open actions, overdue actions, pending CRs | `Gallery`, `Label` counters |
| Project | Header (phase, health, progress), tabs: Risks · Issues · Actions · Change requests | `TabList`, filtered galleries |
| Risk form | Title, category, cause, consequence, likelihood and impact sliders, live score and rating, owner, mitigation | `Slider`, `ComboBox` (people), `EditForm` |
| Action quick-add | Title, owner, due date, source; "Add another" keeps project and source | `EditForm` in new mode |
| Change request form | Type, description, cost and schedule impact, attachment; shows which approval route applies | `EditForm`, `Attachments` |

## Key formulas (Power Fx)

```powerfx
// Live risk score and rating on the risk form
Set(varScore, sldLikelihood.Value * sldImpact.Value);
lblRating.Text = Switch(true,
    varScore >= 20, "Critical",
    varScore >= 12, "High",
    varScore >= 5,  "Medium",
    "Low")

// Health colour for a project card (Health is calculated in the data model)
Switch(ThisItem.Health,
    "Critical", ColorValue("#DC2626"),
    "Delayed",  ColorValue("#D97706"),
    "At Risk",  ColorValue("#D97706"),
    "On Track", ColorValue("#16A34A"),
    ColorValue("#64748B"))

// My overdue actions (delegable filter on an indexed Owner column)
CountRows(Filter(Actions, Owner.Email = User().Email, Status.Value = "Open", 'Due date' < Today()))

// Approval route preview on the change request form
lblRoute.Text = If(
    Value(txtCost.Text) < 25000 && Value(txtDays.Text) < 10, "Project manager",
    Value(txtCost.Text) < 100000 && Value(txtDays.Text) < 30, "Sponsor",
    "Steering committee")
```

## Design rules

* Brand colours from the BrickOps theme. Semantic colours are used only for status, never for decoration.
* Forms are tablet-first: 44 px minimum touch targets, one column, required fields at the top.
* Delegation: filter only on indexed columns (Project, Owner, Status, Due date); no `Search()` on large lists.
* Validation in the app *and* in the list (required columns), so data entered outside the app is also complete.

## Licensing note

A canvas app on SharePoint lists runs with standard Microsoft 365 licences (no premium connectors).
Building and testing needs a work or school account. The free Power Apps Developer Plan requires one.

*Fictional organisation. BrickOps is not affiliated with or endorsed by the LEGO Group.*
