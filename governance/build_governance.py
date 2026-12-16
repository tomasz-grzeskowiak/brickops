"""Governance pack for PRJ-001, generated from data/output/brickops.json.

Outputs (governance/):
  PRJ-001 Weekly Status Report - 2026-W50.docx   filled report for the steering committee week
  Weekly Status Report - Template.docx           the same structure with guidance text, for any project
  RACI.md, STAGE_GATES.md, STAKEHOLDERS.md        Markdown views of the same governance data
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "governance"
DB = json.loads((ROOT / "data" / "output" / "brickops.json").read_text(encoding="utf-8"))
PEOPLE = {p["id"]: p for p in DB["people"]}
AS_OF = DB["meta"]["asOf"]
WEEK = DB["meta"]["reportingWeek"]

MIDNIGHT = RGBColor(0x14, 0x1C, 0x26)
SLATE = RGBColor(0x47, 0x55, 0x69)
MUTED = RGBColor(0x64, 0x74, 0x8B)
RAG = {"G": ("Green", "DCFCE7", "166534"), "A": ("Amber", "FEF3C7", "92400E"), "R": ("Red", "FEE2E2", "991B1B"), "-": ("—", "F1F5F9", "475569")}
DISCLAIMER = ("BrickOps is an independent software engineering portfolio project. All organisations, manufacturing scenarios, project records "
              "and datasets are fictional and created for demonstration purposes. BrickOps is not affiliated with or endorsed by the LEGO Group.")


def name(pid: str | None) -> str:
    return PEOPLE[pid]["name"] if pid else "—"


def d(s: str | None) -> str:
    return date.fromisoformat(s).strftime("%d %b %Y") if s else "—"


def eur(x: float) -> str:
    return f"−€{-x:,.0f}" if x < 0 else f"€{x:,.0f}"


# ---------------------------------------------------------------------------
# docx helpers
# ---------------------------------------------------------------------------
def shade(cell, hex_fill: str):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tc_pr.append(shd)


def set_cell(cell, text: str, bold=False, color: RGBColor | None = None, size=9.5, align=None):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    if align:
        p.alignment = align
    r = p.add_run(text)
    r.bold = bold
    r.font.size = Pt(size)
    if color is not None:
        r.font.color.rgb = color


def table(doc, header: list[str], rows: list[list[str]], widths: list[float] | None = None, rag_col: int | None = None):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.LEFT
    for i, h in enumerate(header):
        set_cell(t.rows[0].cells[i], h, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
        shade(t.rows[0].cells[i], "141C26")
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            set_cell(cells[i], v)
            if rag_col is not None and i == rag_col and v[:1] in "GAR":
                label, fill, fg = RAG[v[:1]]
                set_cell(cells[i], label, bold=True, color=RGBColor.from_string(fg))
                shade(cells[i], fill)
    if widths:
        t.autofit = False
        for i, w in enumerate(widths):
            t.columns[i].width = Cm(w)
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    doc.add_paragraph()
    return t


def heading(doc, text: str, level=1):
    h = doc.add_heading(text, level=level)
    for r in h.runs:
        r.font.color.rgb = MIDNIGHT
        r.font.name = "Segoe UI Semibold"
    return h


def para(doc, text: str, italic=False, color: RGBColor | None = None, size=10):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.italic = italic
    r.font.size = Pt(size)
    if color is not None:
        r.font.color.rgb = color
    return p


def bullets(doc, items: list[str]):
    for it in items:
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(it).font.size = Pt(10)


def base_document(title: str, subtitle: str) -> Document:
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.0)
    sec.top_margin, sec.bottom_margin = Cm(1.8), Cm(1.8)
    st = doc.styles["Normal"]
    st.font.name = "Segoe UI"
    st.font.size = Pt(10)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Segoe UI")
    hdr = sec.header.paragraphs[0]
    hdr.text = "BrickWorks Manufacturing Group (fictional) · Project Management Office"
    hdr.runs[0].font.size = Pt(8)
    hdr.runs[0].font.color.rgb = MUTED
    ftr = sec.footer.paragraphs[0]
    ftr.text = "Fictional data · BrickOps portfolio project · Not affiliated with or endorsed by the LEGO Group"
    ftr.runs[0].font.size = Pt(8)
    ftr.runs[0].font.color.rgb = MUTED
    ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t = doc.add_paragraph()
    r = t.add_run(title)
    r.bold = True
    r.font.size = Pt(20)
    r.font.name = "Segoe UI Semibold"
    r.font.color.rgb = MIDNIGHT
    s = doc.add_paragraph()
    r = s.add_run(subtitle)
    r.font.size = Pt(11)
    r.font.color.rgb = SLATE
    return doc


# ---------------------------------------------------------------------------
# Filled weekly status report for PRJ-001
# ---------------------------------------------------------------------------
def weekly_report() -> Path:
    prj = next(p for p in DB["projects"] if p["id"] == "PRJ-001")
    ms = [m for m in DB["milestones"] if m["projectId"] == "PRJ-001"]
    risks = sorted([r for r in DB["risks"] if r["projectId"] == "PRJ-001" and r["status"] != "Closed"], key=lambda r: -r["score"])
    issues = [i for i in DB["issues"] if i["projectId"] == "PRJ-001"]
    crs = [c for c in DB["changeRequests"] if c["projectId"] == "PRJ-001"]
    acts = [a for a in DB["actions"] if a["projectId"] == "PRJ-001" and a["status"] == "Open"]
    snaps = sorted([s for s in DB["snapshots"] if s["projectId"] == "PRJ-001"], key=lambda s: s["date"])
    prev, cur = snaps[-2], snaps[-1]
    var_pct = (prj["forecastAtCompletion"] - prj["budget"]) / prj["budget"]
    site = next(s for s in DB["sites"] if s["id"] == prj["siteId"])

    doc = base_document("Weekly Project Status Report", f"{prj['id']} {prj['name']} · Week {WEEK[-2:]}, {WEEK[:4]} · data as of {d(AS_OF)}")

    table(doc, ["Field", "Value", "Field", "Value"], [
        ["Project", f"{prj['id']} {prj['name']}", "Site", f"{site['name']} · Moulding Hall 2"],
        ["Project manager", name(prj["projectManagerId"]), "Sponsor", name(prj["sponsorId"])],
        ["Phase", prj["phase"], "Progress", f"{prj['progress']:.0%}"],
        ["Planned end", d(prj["plannedEndDate"]), "Report prepared by", f"{name('EMP-012')} (project assistant)"],
    ], widths=[3.2, 5.3, 3.4, 5.1])

    heading(doc, "1. Overall status", 1)
    table(doc, ["Dimension", "Status", "Comment"], [
        ["Overall", "A", "; ".join(prj["healthReasons"]) + "."],
        ["Schedule", "A", "Conveyor drive modules arrive about 3 weeks late. Installation (planned 20 Dec) is re-planned through CR-001."],
        ["Budget", "A", f"Forecast {eur(prj['forecastAtCompletion'])} against budget {eur(prj['budget'])} ({var_pct:+.1%}). Includes approved CR-002."],
        ["Scope", "G", "No scope change. Accumulation zone (CR-002) is included in the baseline."],
        ["Risks", "R", "RSK-001 (score 20) has materialised as issue ISS-001."],
        ["Resources", "G", "Installation crew and controls engineer confirmed for January windows."],
    ], widths=[2.6, 2.0, 12.4], rag_col=1)

    heading(doc, "2. Summary for the steering committee", 1)
    para(doc, ("Factory acceptance test passed on 27 Oct. The supplier has confirmed a late delivery of the conveyor drive modules "
               "(ISS-001), so installation cannot be completed on 20 Dec. CR-001 asks for a 3-week extension of the installation "
               "window (+€65,000, +21 days) so that installation stays in low-volume weekend windows instead of the December peak. "
               "Expected benefit of the project is unchanged: throughput returns from 104.5 to 119.6 boxes/h."))
    para(doc, "Decision required: approve or reject CR-001 at the steering committee on 16 Dec 2026.", color=MIDNIGHT)

    heading(doc, "3. Progress", 1)
    heading(doc, "Completed this week", 2)
    bullets(doc, ["Supplier confirmed new delivery window for drive modules (ISS-001 raised 27 Nov, root cause: supplier production backlog).",
                  "CR-001 impact assessment completed with production planning and finance.",
                  "Updated installation sequence drafted for two weekend windows in January."])
    heading(doc, "Planned next week", 2)
    bullets(doc, ["Steering committee decision on CR-001.", "Confirm the delivery date in writing (ACT-053).",
                  "Re-plan installation windows with production planning (ACT-054).", "Update the business case with the revised schedule (ACT-056, overdue)."])

    heading(doc, "4. Milestones", 1)
    rows = []
    for m in ms:
        late = m["daysLate"] if m["daysLate"] is not None else None
        rows.append([m["name"], d(m["plannedDate"]), d(m["actualDate"]), m["status"], "" if late is None else f"{late:+d}"])
    table(doc, ["Milestone", "Planned", "Actual", "Status", "Days late"], rows, widths=[6.8, 2.6, 2.6, 2.6, 2.4])

    heading(doc, "5. Budget (EUR)", 1)
    table(doc, ["Approved budget", "Actual cost to date", "Forecast at completion", "Variance", "Spent"], [[
        eur(prj["budget"]), eur(prj["actualCost"]), eur(prj["forecastAtCompletion"]), eur(prj["budget"] - prj["forecastAtCompletion"]),
        f"{prj['actualCost'] / prj['budget']:.0%}"]], widths=[3.4, 3.4, 3.6, 3.2, 3.4])

    heading(doc, "6. Risks and issues", 1)
    table(doc, ["ID", "Risk", "L×I", "Rating", "Owner", "Mitigation"],
          [[r["id"], r["title"], str(r["score"]), r["rating"], name(r["ownerId"]), r["mitigation"]] for r in risks],
          widths=[1.9, 4.5, 1.1, 1.8, 2.6, 5.1])
    table(doc, ["ID", "Issue", "Severity", "Status", "Raised", "Owner"],
          [[i["id"], i["title"], i["severity"], i["status"], d(i["raisedDate"]), name(i.get("ownerId"))] for i in issues],
          widths=[1.9, 6.3, 1.8, 2.0, 2.4, 2.6])

    heading(doc, "7. Change requests", 1)
    table(doc, ["ID", "Title", "Type", "Status", "Cost", "Days"],
          [[c["id"], c["title"], c["type"], c["status"], eur(c["costImpact"]), str(c["scheduleImpactDays"])] for c in crs],
          widths=[1.9, 6.7, 2.6, 2.2, 2.0, 1.6])

    heading(doc, "8. Open actions", 1)
    table(doc, ["ID", "Action", "Owner", "Due", "Status"],
          [[a["id"], a["title"], name(a["ownerId"]), d(a["dueDate"]), "Overdue" if a["dueDate"] < AS_OF else "Open"] for a in acts],
          widths=[1.9, 7.9, 3.0, 2.4, 1.8])

    heading(doc, "9. Trend since last report", 1)
    table(doc, ["Indicator", f"{prev['week']}", f"{cur['week']}"], [
        ["Actual cost to date", eur(prev["actualCost"]), eur(cur["actualCost"])],
        ["Milestones completed", str(prev["milestonesCompleted"]), str(cur["milestonesCompleted"])],
        ["Milestones overdue", str(prev["milestonesOverdue"]), str(cur["milestonesOverdue"])],
        ["Open risks (critical)", f"{prev['openRisks']} ({prev['openCriticalRisks']})", f"{cur['openRisks']} ({cur['openCriticalRisks']})"],
    ], widths=[6.0, 4.0, 4.0])

    para(doc, DISCLAIMER, italic=True, color=MUTED, size=8)
    path = OUT / f"PRJ-001 Weekly Status Report - {WEEK}.docx"
    doc.core_properties.title = f"PRJ-001 Weekly Status Report {WEEK}"
    doc.core_properties.author = "BrickOps portfolio project"
    doc.save(path)
    return path


# ---------------------------------------------------------------------------
# Blank template
# ---------------------------------------------------------------------------
def template() -> Path:
    doc = base_document("Weekly Project Status Report", "Template · fill in by Thursday 12:00, submitted to the PMO SharePoint library")
    para(doc, "Guidance text is in italics. Replace it, and delete rows that do not apply. Status rules are in the KPI dictionary.", italic=True, color=MUTED)
    table(doc, ["Field", "Value", "Field", "Value"], [
        ["Project", "<PRJ-ID Name>", "Site", "<site · area>"], ["Project manager", "<name>", "Sponsor", "<name>"],
        ["Phase", "<Initiation … Closed>", "Progress", "<0–100%>"], ["Planned end", "<date>", "Report prepared by", "<name>"],
    ], widths=[3.2, 5.3, 3.4, 5.1])
    heading(doc, "1. Overall status", 1)
    table(doc, ["Dimension", "Status", "Comment"], [[dim, "G / A / R", "<one sentence: why this colour>"]
                                                   for dim in ("Overall", "Schedule", "Budget", "Scope", "Risks", "Resources")], widths=[2.6, 2.0, 12.4])
    para(doc, "Green: on plan. Amber: forecast ≥3% over budget, or a milestone at risk, or an open critical risk. Red: forecast ≥10% over budget, "
              "planned end passed, or a milestone more than 30 days overdue.", italic=True, color=MUTED, size=9)
    heading(doc, "2. Summary for the steering committee", 1)
    para(doc, "<3–5 sentences: what happened, what it means, what you need from the committee.>", italic=True, color=MUTED)
    heading(doc, "3. Progress", 1)
    heading(doc, "Completed this week", 2)
    bullets(doc, ["<deliverable or milestone>"])
    heading(doc, "Planned next week", 2)
    bullets(doc, ["<planned work>"])
    for n, (title, header) in enumerate([
        ("Milestones", ["Milestone", "Planned", "Actual / forecast", "Status", "Days late"]),
        ("Budget (EUR)", ["Approved budget", "Actual cost to date", "Forecast at completion", "Variance", "Spent"]),
        ("Risks and issues", ["ID", "Risk / issue", "L×I or severity", "Rating", "Owner", "Mitigation"]),
        ("Change requests", ["ID", "Title", "Type", "Status", "Cost", "Days"]),
        ("Open actions", ["ID", "Action", "Owner", "Due", "Status"]),
        ("Decisions required", ["Decision", "Options", "Recommendation", "Needed by"]),
    ], start=4):
        heading(doc, f"{n}. {title}", 1)
        table(doc, header, [["" for _ in header] for _ in range(2)])
    para(doc, DISCLAIMER, italic=True, color=MUTED, size=8)
    path = OUT / "Weekly Status Report - Template.docx"
    doc.core_properties.title = "Weekly Project Status Report - Template"
    doc.save(path)
    return path


# ---------------------------------------------------------------------------
# Markdown views
# ---------------------------------------------------------------------------
def markdown() -> list[Path]:
    cs = DB["caseStudy"]
    raci = cs["raci"]
    lines = ["# RACI matrix — PRJ-001 Automated Conveyor Upgrade", "",
             "R = responsible (does the work) · A = accountable (one per activity, signs off) · C = consulted · I = informed", "",
             "| Activity | " + " | ".join(raci["roles"]) + " |", "|---|" + "---|" * len(raci["roles"])]
    for row in raci["rows"]:
        lines.append(f"| {row['activity']} | " + " | ".join(row["assignments"]) + " |")
    lines += ["", "Checks applied when the matrix was built:", "",
              "* exactly one **A** per activity;", "* at least one **R** per activity;",
              "* the project assistant is **R** for reporting and the risk register, so the PM stays **A** without doing the admin.", "",
              "_Fictional organisation and people._"]
    for row in raci["rows"]:
        assert row["assignments"].count("A") == 1, row
        assert "R" in row["assignments"], row
    p1 = OUT / "RACI.md"
    p1.write_text("\n".join(lines) + "\n", encoding="utf-8")

    lines = ["# Stage gates — PRJ-001", "",
             "Every project passes six gates. A gate is passed when all criteria are met and the sponsor signs the gate decision.", ""]
    for g in cs["stageGates"]:
        lines += [f"## {g['gate']} — {g['status']}" + (f" ({d(g['date'])})" if g["date"] else ""), ""]
        lines += [f"- [{'x' if c['done'] else ' '}] {c['name']}" for c in g["criteria"]]
        lines.append("")
    lines += ["## Gate decision record", "", "| Field | Content |", "|---|---|",
              "| Gate | Initiation / Planning / Design / Implementation / Validation / Handover |", "| Decision | Go · Go with conditions · Hold · Stop |",
              "| Conditions | What must be closed, by whom, by when |", "| Signed | Sponsor, project manager, date |", "",
              "_Fictional organisation and people._"]
    p2 = OUT / "STAGE_GATES.md"
    p2.write_text("\n".join(lines) + "\n", encoding="utf-8")

    lines = ["# Stakeholder map — PRJ-001", "", "Influence and interest on a 1–5 scale. The quadrant sets how we engage.", "",
             "| Stakeholder | Role in project | Influence | Interest | Engagement |", "|---|---|---|---|---|"]
    for s in cs["stakeholders"]:
        q = ("Manage closely" if s["influence"] >= 4 and s["interest"] >= 4 else "Keep satisfied" if s["influence"] >= 4
             else "Keep informed" if s["interest"] >= 4 else "Monitor")
        lines.append(f"| {name(s['personId'])} | {s['projectRole']} | {s['influence']} | {s['interest']} | {q} |")
    lines += ["", "_Fictional organisation and people._"]
    p3 = OUT / "STAKEHOLDERS.md"
    p3.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return [p1, p2, p3]


if __name__ == "__main__":
    for p in [weekly_report(), template(), *markdown()]:
        print("wrote", p.relative_to(ROOT))
