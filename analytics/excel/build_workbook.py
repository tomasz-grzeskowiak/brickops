"""Build 'BrickOps - Manufacturing Portfolio Analysis.xlsx' from data/output/brickops.json.

Step 1 (this script, xlsxwriter): tables, formulas, validation, conditional formatting, charts.
Step 2 (enhance_workbook.py, Excel COM automation): PivotTables, PivotChart, slicers,
Power Query, Scenario Manager, What-if data tables, full recalculation.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import xlsxwriter
from xlsxwriter.utility import xl_rowcol_to_cell

ROOT = Path(__file__).resolve().parents[2]
DB = json.loads((ROOT / "data" / "output" / "brickops.json").read_text(encoding="utf-8"))
import os
OUT = Path(os.environ.get("BRICKOPS_XLSX_OUT", ROOT / "analytics" / "excel" / "build" / "BrickOps - Manufacturing Portfolio Analysis (base).xlsx"))

MIDNIGHT, YELLOW, SLATE, CANVAS, BLUE = "#141C26", "#FFCE32", "#475569", "#F8FAFC", "#2563EB"
GREEN, AMBER, RED, GREY = "#16A34A", "#D97706", "#DC2626", "#64748B"
INPUT_FILL = "#FFF4CC"

people = {p["id"]: p["name"] for p in DB["people"]}
projects = {p["id"]: p for p in DB["projects"]}


import re

_FUT = re.compile(r"(?<![\w.])(XLOOKUP|XMATCH|MAXIFS|HSTACK|CHOOSECOLS|SORTBY|LET|UNIQUE|SEQUENCE)\(")
_XLWS = re.compile(r"(?<![\w.])(FILTER|SORT)\(")


def fut(formula: str) -> str:
    """Add the _xlfn./_xlws. prefixes Excel needs for dynamic-array era functions.

    xlsxwriter's automatic prefixing is skipped for formulas that already contain
    '_xlfn.' (needed for LET parameters), so formulas with LET are prefixed here.
    """
    formula = formula.replace("_xlfn.", "")
    formula = _FUT.sub(lambda m: f"_xlfn.{m.group(1)}(", formula)
    formula = _XLWS.sub(lambda m: f"_xlfn._xlws.{m.group(1)}(", formula)
    return formula


def dt(s: str | None):
    return date.fromisoformat(s) if s else None


wb = xlsxwriter.Workbook(str(OUT), {"use_future_functions": True, "default_date_format": "yyyy-mm-dd"})
wb.set_properties({"title": "BrickOps - Manufacturing Portfolio Analysis", "author": "BrickOps portfolio project",
                   "comments": "Fictional, synthetically generated data. Not affiliated with the LEGO Group."})
wb.set_size(1600, 1000)

F = {
    "title": wb.add_format({"font_name": "Segoe UI Semibold", "font_size": 20, "font_color": MIDNIGHT}),
    "subtitle": wb.add_format({"font_name": "Segoe UI", "font_size": 11, "font_color": SLATE}),
    "h2": wb.add_format({"font_name": "Segoe UI Semibold", "font_size": 13, "font_color": MIDNIGHT, "bottom": 2, "bottom_color": YELLOW}),
    "label": wb.add_format({"font_name": "Segoe UI", "font_size": 10, "font_color": SLATE}),
    "text": wb.add_format({"font_name": "Segoe UI", "font_size": 10, "text_wrap": True, "valign": "top"}),
    "bold": wb.add_format({"font_name": "Segoe UI Semibold", "font_size": 10}),
    "input": wb.add_format({"bg_color": INPUT_FILL, "font_color": "#1E3A8A", "border": 1, "border_color": "#E5C15A", "font_name": "Segoe UI", "font_size": 10}),
    "input_pct": wb.add_format({"bg_color": INPUT_FILL, "font_color": "#1E3A8A", "border": 1, "border_color": "#E5C15A", "num_format": "0.0%", "font_name": "Segoe UI", "font_size": 10}),
    "input_eur": wb.add_format({"bg_color": INPUT_FILL, "font_color": "#1E3A8A", "border": 1, "border_color": "#E5C15A", "num_format": "€ #,##0", "font_name": "Segoe UI", "font_size": 10}),
    "input_dec": wb.add_format({"bg_color": INPUT_FILL, "font_color": "#1E3A8A", "border": 1, "border_color": "#E5C15A", "num_format": "#,##0.00", "font_name": "Segoe UI", "font_size": 10}),
    "input_date": wb.add_format({"bg_color": INPUT_FILL, "font_color": "#1E3A8A", "border": 1, "border_color": "#E5C15A", "num_format": "yyyy-mm-dd", "font_name": "Segoe UI", "font_size": 10}),
    "calc": wb.add_format({"num_format": "#,##0.0", "font_name": "Segoe UI", "font_size": 10, "border": 1, "border_color": "#E2E8F0"}),
    "calc_int": wb.add_format({"num_format": "#,##0", "font_name": "Segoe UI", "font_size": 10, "border": 1, "border_color": "#E2E8F0"}),
    "calc_pct": wb.add_format({"num_format": "0.0%", "font_name": "Segoe UI", "font_size": 10, "border": 1, "border_color": "#E2E8F0"}),
    "calc_eur": wb.add_format({"num_format": "€ #,##0", "font_name": "Segoe UI", "font_size": 10, "border": 1, "border_color": "#E2E8F0"}),
    "calc_txt": wb.add_format({"font_name": "Segoe UI", "font_size": 10, "border": 1, "border_color": "#E2E8F0"}),
    "out": wb.add_format({"bg_color": MIDNIGHT, "font_color": "#FFFFFF", "bold": True, "num_format": "#,##0.0", "font_name": "Segoe UI", "font_size": 11, "border": 1, "border_color": MIDNIGHT}),
    "out_pct": wb.add_format({"bg_color": MIDNIGHT, "font_color": "#FFFFFF", "bold": True, "num_format": "0.0%", "font_name": "Segoe UI", "font_size": 11}),
    "out_eur": wb.add_format({"bg_color": MIDNIGHT, "font_color": "#FFFFFF", "bold": True, "num_format": "€ #,##0", "font_name": "Segoe UI", "font_size": 11}),
    "out_txt": wb.add_format({"bg_color": MIDNIGHT, "font_color": YELLOW, "bold": True, "font_name": "Segoe UI", "font_size": 11}),
    "out_yrs": wb.add_format({"bg_color": MIDNIGHT, "font_color": "#FFFFFF", "bold": True, "num_format": '0.0 "years"', "font_name": "Segoe UI", "font_size": 11}),
    "kpi_label": wb.add_format({"font_name": "Segoe UI", "font_size": 9, "font_color": SLATE, "bg_color": "#FFFFFF", "top": 5, "top_color": YELLOW, "left": 1, "right": 1, "left_color": "#E2E8F0", "right_color": "#E2E8F0"}),
    "kpi_value": wb.add_format({"font_name": "Segoe UI Semibold", "font_size": 18, "font_color": MIDNIGHT, "bg_color": "#FFFFFF", "num_format": "#,##0", "left": 1, "right": 1, "bottom": 1, "left_color": "#E2E8F0", "right_color": "#E2E8F0", "bottom_color": "#E2E8F0", "align": "left"}),
    "kpi_eur": wb.add_format({"font_name": "Segoe UI Semibold", "font_size": 18, "font_color": MIDNIGHT, "bg_color": "#FFFFFF", "num_format": '€ #,##0.0,,"M"', "left": 1, "right": 1, "bottom": 1, "left_color": "#E2E8F0", "right_color": "#E2E8F0", "bottom_color": "#E2E8F0", "align": "left"}),
    "kpi_pct": wb.add_format({"font_name": "Segoe UI Semibold", "font_size": 18, "font_color": MIDNIGHT, "bg_color": "#FFFFFF", "num_format": "0.0%", "left": 1, "right": 1, "bottom": 1, "left_color": "#E2E8F0", "right_color": "#E2E8F0", "bottom_color": "#E2E8F0", "align": "left"}),
    "th": wb.add_format({"bold": True, "bg_color": MIDNIGHT, "font_color": "#FFFFFF", "font_name": "Segoe UI", "font_size": 10, "border": 1, "border_color": MIDNIGHT}),
    "legend_input": wb.add_format({"bg_color": INPUT_FILL, "border": 1, "border_color": "#E5C15A"}),
    "legend_calc": wb.add_format({"bg_color": "#FFFFFF", "border": 1, "border_color": "#E2E8F0"}),
    "legend_out": wb.add_format({"bg_color": MIDNIGHT}),
    "legend_data": wb.add_format({"bg_color": "#E2E8F0"}),
    "link": wb.add_format({"font_color": BLUE, "underline": 1, "font_name": "Segoe UI", "font_size": 10}),
    "note": wb.add_format({"font_name": "Segoe UI", "font_size": 9, "italic": True, "font_color": GREY, "text_wrap": True, "valign": "top"}),
    "note1": wb.add_format({"font_name": "Segoe UI", "font_size": 9, "italic": True, "font_color": GREY}),
    "asof": wb.add_format({"font_name": "Segoe UI", "font_size": 11, "font_color": SLATE, "num_format": '"Data as of "d mmm yyyy', "align": "left"}),
    "date": wb.add_format({"num_format": "yyyy-mm-dd"}),
    "eur": wb.add_format({"num_format": "€ #,##0"}),
    "pct": wb.add_format({"num_format": "0.0%"}),
    "num1": wb.add_format({"num_format": "#,##0.0"}),
    "int": wb.add_format({"num_format": "#,##0"}),
    "month": wb.add_format({"num_format": "mmm yyyy"}),
    "banner": wb.add_format({"bg_color": MIDNIGHT, "font_color": "#FFFFFF", "font_name": "Segoe UI Semibold", "font_size": 10}),
    "banner_y": wb.add_format({"bg_color": MIDNIGHT, "font_color": YELLOW, "font_name": "Segoe UI Semibold", "font_size": 10}),
}
cf = {  # conditional formats
    "green": wb.add_format({"bg_color": "#DCFCE7", "font_color": "#166534"}),
    "amber": wb.add_format({"bg_color": "#FEF3C7", "font_color": "#92400E"}),
    "orange": wb.add_format({"bg_color": "#FFEDD5", "font_color": "#9A3412"}),
    "red": wb.add_format({"bg_color": "#FEE2E2", "font_color": "#991B1B"}),
    "grey": wb.add_format({"bg_color": "#F1F5F9", "font_color": "#475569"}),
    "neg": wb.add_format({"font_color": RED}),
}

SHEET_ORDER = []


def sheet(name: str, tab: str | None = None, grid: bool = False):
    ws = wb.add_worksheet(name)
    if tab:
        ws.set_tab_color(tab)
    if not grid:
        ws.hide_gridlines(2)
    ws.set_default_row(18)
    SHEET_ORDER.append(name)
    return ws


def banner(ws, text: str, width: int = 12):
    ws.merge_range(0, 0, 0, width, "  BrickOps  ·  " + text + "   |   Fictional, synthetic data  ·  Not affiliated with the LEGO Group", F["banner"])
    ws.set_row(0, 22)
    ws.set_row(1, 34)


def add_table(ws, first_row: int, first_col: int, name: str, columns: list[dict], rows: list[list], style="Table Style Medium 2"):
    last_row = first_row + max(len(rows), 1)
    last_col = first_col + len(columns) - 1
    ws.add_table(first_row, first_col, last_row, last_col, {"name": name, "data": rows, "columns": columns, "style": style})
    return last_row, last_col


def health_cf(ws, rng: str):
    for value, fmt in (("On Track", "green"), ("At Risk", "amber"), ("Delayed", "orange"), ("Critical", "red"), ("Not applicable", "grey")):
        ws.conditional_format(rng, {"type": "cell", "criteria": "==", "value": f'"{value}"', "format": cf[fmt]})


def rating_cf(ws, rng: str):
    for value, fmt in (("Low", "green"), ("Medium", "amber"), ("High", "orange"), ("Critical", "red")):
        ws.conditional_format(rng, {"type": "cell", "criteria": "==", "value": f'"{value}"', "format": cf[fmt]})


# =========================================================================
# Sheets (created in display order)
# =========================================================================
ws_start = sheet("Start", YELLOW)
ws_dash = sheet("Dashboard", YELLOW)
ws_flow = sheet("Material Flow", BLUE)
ws_bc = sheet("Business Case", BLUE)
ws_rm = sheet("Risk Matrix", RED)
ws_proj = sheet("Projects", SLATE)
ws_ms = sheet("Milestones", SLATE)
ws_cost = sheet("Costs", SLATE)
ws_risk = sheet("Risks", SLATE)
ws_iss = sheet("Issues", SLATE)
ws_cr = sheet("Change Requests", SLATE)
ws_act = sheet("Actions", SLATE)
ws_eq = sheet("Equipment", SLATE)
ws_eqm = sheet("Equipment Data", SLATE)
ws_kpi = sheet("KPI Dictionary", GREY)
ws_dd = sheet("Data Dictionary", GREY)
ws_cfg = sheet("Config", GREY)

# =========================================================================
# Config
# =========================================================================
banner(ws_cfg, "Configuration and reference lists", 10)
ws_cfg.write("A3", "Configuration", F["title"])
ws_cfg.write("A5", "Reporting date (as of)", F["label"])
ws_cfg.write_datetime("B5", dt(DB["meta"]["asOf"]), F["input_date"])
wb.define_name("AsOfDate", "=Config!$B$5")
ws_cfg.write("C5", "All 'overdue' and 'days late' calculations use this date.", F["note"])
ws_cfg.write("A6", "Currency", F["label"])
ws_cfg.write("B6", "EUR", F["input"])
ws_cfg.set_column("A:A", 30)
ws_cfg.set_column("B:B", 16)
ws_cfg.set_column("C:C", 30)
ws_cfg.set_column("E:K", 20)

ws_cfg.write("A8", "Risk rating bands (score = likelihood × impact)", F["h2"])
add_table(ws_cfg, 9, 0, "tblRiskBands", [{"header": "Min score"}, {"header": "Rating"}],
          [[1, "Low"], [5, "Medium"], [12, "High"], [20, "Critical"]])

ws_cfg.write("A16", "Health rule thresholds", F["h2"])
ws_cfg.write("A17", "Critical: forecast over budget by at least", F["label"])
ws_cfg.write_number("B17", 0.10, F["input_pct"])
ws_cfg.write("A18", "At Risk: forecast over budget by at least", F["label"])
ws_cfg.write_number("B18", 0.03, F["input_pct"])
ws_cfg.write("A19", "Critical: milestone overdue more than (days)", F["label"])
ws_cfg.write_number("B19", 30, F["input"])
wb.define_name("CriticalOverrun", "=Config!$B$17")
wb.define_name("AtRiskOverrun", "=Config!$B$18")
wb.define_name("CriticalDaysLate", "=Config!$B$19")
ws_cfg.write("C17", "Used by the 'Rule health' column on the Projects sheet. The full rule set is in the KPI Dictionary.", F["note"])

lists = {
    "Sites": ["All"] + [s["id"] for s in DB["sites"]],
    "Categories": ["All"] + sorted({p["category"] for p in DB["projects"]}),
    "Health": ["On Track", "At Risk", "Delayed", "Critical", "Not applicable"],
    "Phases": ["Initiation", "Planning", "Design", "Implementation", "Validation", "Handover", "Closed", "On Hold", "Cancelled"],
    "RiskStatus": ["Open", "Mitigating", "Closed"],
    "Scale": [1, 2, 3, 4, 5],
    "ActionStatus": ["Open", "Done"],
}
col = 4
for lname, values in lists.items():
    ws_cfg.write(8, col, lname, F["th"])
    for i, v in enumerate(values):
        ws_cfg.write(9 + i, col, v)
    wb.define_name(f"list{lname}", f"=Config!${chr(65 + col)}$10:${chr(65 + col)}${9 + len(values)}")
    col += 1

add_table(ws_cfg, 24, 0, "tblSites", [{"header": "Site ID"}, {"header": "Site"}, {"header": "Region"}, {"header": "Country"}],
          [[s["id"], s["name"], s["region"], s["country"]] for s in DB["sites"]])
ws_cfg.write("A23", "Manufacturing sites (fictional)", F["h2"])
add_table(ws_cfg, 33, 0, "tblPeople", [{"header": "Person ID"}, {"header": "Name"}, {"header": "Business role"}, {"header": "Department"}, {"header": "Site ID"}],
          [[p["id"], p["name"], p["role"], p["department"], p["siteId"]] for p in DB["people"]])
ws_cfg.write("A32", "People (fictional)", F["h2"])

# =========================================================================
# Projects
# =========================================================================
banner(ws_proj, "Project portfolio", 26)
ws_proj.write("A2", "Project portfolio", F["title"])
ws_proj.write("A3", "Source data (grey headers) and calculated columns (formulas). Filter with the table buttons.", F["subtitle"])
proj_cols = [
    {"header": "Project ID"}, {"header": "Project"}, {"header": "Site ID"},
    {"header": "Site", "formula": "=XLOOKUP([@[Site ID]],tblSites[Site ID],tblSites[Site],\"Unknown site\")"},
    {"header": "Category"}, {"header": "Priority"}, {"header": "Strategic"}, {"header": "Phase"}, {"header": "Health"},
    {"header": "Project manager"}, {"header": "Sponsor"},
    {"header": "Start", "format": F["date"]}, {"header": "Planned end", "format": F["date"]}, {"header": "Actual end", "format": F["date"]},
    {"header": "Progress", "format": F["pct"]},
    {"header": "Budget", "format": F["eur"]}, {"header": "Actual cost", "format": F["eur"]}, {"header": "Forecast at completion", "format": F["eur"]},
    {"header": "Budget variance", "format": F["eur"], "formula": "=[@Budget]-[@[Forecast at completion]]"},
    {"header": "Variance share", "format": F["pct"], "formula": "=IF([@Budget]=0,\"N/A\",[@[Budget variance]]/[@Budget])"},
    {"header": "Spent share", "format": F["pct"], "formula": "=IF([@Budget]=0,\"N/A\",[@[Actual cost]]/[@Budget])"},
    {"header": "Overdue milestones", "formula": "=COUNTIFS(tblMilestones[Project ID],[@[Project ID]],tblMilestones[Status],\"Overdue\")"},
    {"header": "Max days late", "formula": "=MAX(0,MAXIFS(tblMilestones[Days late],tblMilestones[Project ID],[@[Project ID]],tblMilestones[Status],\"Overdue\"))"},
    {"header": "Open risks", "formula": "=COUNTIFS(tblRisks[Project ID],[@[Project ID]],tblRisks[Status],\"<>Closed\")"},
    {"header": "Open critical risks", "formula": "=COUNTIFS(tblRisks[Project ID],[@[Project ID]],tblRisks[Status],\"<>Closed\",tblRisks[Rating],\"Critical\")"},
    {"header": "Rule health", "formula": fut(
        "=_xlfn.LET(_xlpm.ph,[@Phase],_xlpm.v,IF([@Budget]=0,0,[@[Budget variance]]/[@Budget]),"
        "_xlpm.pastEnd,AND([@[Planned end]]<AsOfDate,[@[Actual end]]=\"\"),"
        "IF(OR(_xlpm.ph=\"Closed\",_xlpm.ph=\"Cancelled\",_xlpm.ph=\"On Hold\"),\"Not applicable\","
        "IF(OR(_xlpm.v<=-CriticalOverrun,_xlpm.pastEnd,[@[Max days late]]>CriticalDaysLate),\"Critical\","
        "IF([@[Overdue milestones]]>0,\"Delayed\",IF(OR(_xlpm.v<=-AtRiskOverrun,[@[Open critical risks]]>0),\"At Risk\",\"On Track\")))))")},
    {"header": "Rule check", "formula": "=IF([@[Rule health]]=[@Health],\"OK\",\"Check\")"},
]
proj_rows = []
for p in DB["projects"]:
    proj_rows.append([p["id"], p["name"], p["siteId"], None, p["category"], p["priority"], "Yes" if p["strategic"] else "No", p["phase"], p["health"],
                      people[p["projectManagerId"]], people[p["sponsorId"]], dt(p["startDate"]), dt(p["plannedEndDate"]), dt(p["actualEndDate"]),
                      p["progress"], p["budget"], p["actualCost"], p["forecastAtCompletion"]] + [None] * 9)
last, _ = add_table(ws_proj, 4, 0, "tblProjects", proj_cols, proj_rows)
ws_proj.set_column("A:A", 11); ws_proj.set_column("B:B", 34); ws_proj.set_column("C:C", 8); ws_proj.set_column("D:D", 34)
ws_proj.set_column("E:K", 16); ws_proj.set_column("L:N", 11); ws_proj.set_column("O:O", 10); ws_proj.set_column("P:S", 15)
ws_proj.set_column("T:Y", 12); ws_proj.set_column("Z:AA", 13)
health_cf(ws_proj, f"I6:I{last + 1}")
health_cf(ws_proj, f"Z6:Z{last + 1}")
ws_proj.conditional_format(f"O6:O{last + 1}", {"type": "data_bar", "bar_color": YELLOW, "bar_solid": True, "min_type": "num", "min_value": 0, "max_type": "num", "max_value": 1})
ws_proj.conditional_format(f"S6:T{last + 1}", {"type": "cell", "criteria": "<", "value": 0, "format": cf["neg"]})
ws_proj.conditional_format(f"AA6:AA{last + 1}", {"type": "cell", "criteria": "==", "value": '"Check"', "format": cf["red"]})
ws_proj.freeze_panes(5, 2)
ws_proj.data_validation(f"I6:I{last + 1}", {"validate": "list", "source": "=listHealth"})
ws_proj.data_validation(f"H6:H{last + 1}", {"validate": "list", "source": "=listPhases"})

# =========================================================================
# Milestones
# =========================================================================
banner(ws_ms, "Milestones", 10)
ws_ms.write("A2", "Milestones", F["title"])
ws_ms.write("A3", "Status and days late are calculated from planned/actual dates and the reporting date (Config!B5).", F["subtitle"])
ms_cols = [
    {"header": "Milestone ID"}, {"header": "Project ID"}, {"header": "Milestone"}, {"header": "Stage gate"},
    {"header": "Planned date", "format": F["date"]}, {"header": "Actual date", "format": F["date"]},
    {"header": "Status", "formula": fut(
        "=_xlfn.LET(_xlpm.ph,XLOOKUP([@[Project ID]],tblProjects[Project ID],tblProjects[Phase]),"
        "IF([@[Actual date]]<>\"\",\"Completed\",IF(_xlpm.ph=\"Cancelled\",\"Cancelled\","
        "IF(AND([@[Planned date]]<AsOfDate,_xlpm.ph<>\"On Hold\"),\"Overdue\",\"Upcoming\"))))")},
    {"header": "Days late", "formula": "=IF([@Status]=\"Completed\",[@[Actual date]]-[@[Planned date]],IF([@Status]=\"Overdue\",AsOfDate-[@[Planned date]],\"\"))"},
    {"header": "Project", "formula": "=XLOOKUP([@[Project ID]],tblProjects[Project ID],tblProjects[Project])"},
]
ms_rows = [[m["id"], m["projectId"], m["name"], "Yes" if m["isGate"] else "No", dt(m["plannedDate"]), dt(m["actualDate"]), None, None, None] for m in DB["milestones"]]
last, _ = add_table(ws_ms, 4, 0, "tblMilestones", ms_cols, ms_rows)
ws_ms.set_column("A:B", 12); ws_ms.set_column("C:C", 36); ws_ms.set_column("D:H", 12); ws_ms.set_column("I:I", 34)
for value, fmt in (("Completed", "green"), ("Overdue", "red"), ("Upcoming", "grey"), ("Cancelled", "grey")):
    ws_ms.conditional_format(f"G6:G{last + 1}", {"type": "cell", "criteria": "==", "value": f'"{value}"', "format": cf[fmt]})
ws_ms.freeze_panes(5, 0)

# =========================================================================
# Costs
# =========================================================================
banner(ws_cost, "Cost transactions", 8)
ws_cost.write("A2", "Cost transactions", F["title"])
ws_cost.write("A3", "Actual expenditure per project. Source for the monthly spend chart and the PivotTable on 'Cost Analysis'.", F["subtitle"])
cost_cols = [
    {"header": "Transaction ID"}, {"header": "Project ID"},
    {"header": "Site ID", "formula": "=XLOOKUP([@[Project ID]],tblProjects[Project ID],tblProjects[Site ID])"},
    {"header": "Category", "formula": "=XLOOKUP([@[Project ID]],tblProjects[Project ID],tblProjects[Category])"},
    {"header": "Date", "format": F["date"]},
    {"header": "Month", "format": F["month"], "formula": "=DATE(YEAR([@Date]),MONTH([@Date]),1)"},
    {"header": "Cost type"}, {"header": "Amount", "format": F["eur"]},
]
cost_rows = [[t["id"], t["projectId"], None, None, dt(t["date"]), None, t["category"], t["amount"]] for t in DB["costs"]]
last, _ = add_table(ws_cost, 4, 0, "tblCosts", cost_cols, cost_rows)
ws_cost.set_column("A:D", 14); ws_cost.set_column("D:D", 20); ws_cost.set_column("E:H", 14)
ws_cost.freeze_panes(5, 0)

# =========================================================================
# Risks
# =========================================================================
banner(ws_risk, "Risk register", 18)
ws_risk.write("A2", "Risk register", F["title"])
ws_risk.write("A3", "Score = likelihood × impact; rating from tblRiskBands (Config). Likelihood and impact are validated (1-5).", F["subtitle"])
risk_cols = [
    {"header": "Risk ID"}, {"header": "Project ID"},
    {"header": "Site ID", "formula": "=XLOOKUP([@[Project ID]],tblProjects[Project ID],tblProjects[Site ID])"},
    {"header": "Title"}, {"header": "Category"}, {"header": "Cause"}, {"header": "Consequence"},
    {"header": "Likelihood"}, {"header": "Impact"},
    {"header": "Score", "formula": "=[@Likelihood]*[@Impact]"},
    {"header": "Rating", "formula": "=XLOOKUP([@Score],tblRiskBands[Min score],tblRiskBands[Rating],\"Invalid\",-1)"},
    {"header": "Mitigation"},
    {"header": "Residual likelihood"}, {"header": "Residual impact"},
    {"header": "Residual score", "formula": "=[@[Residual likelihood]]*[@[Residual impact]]"},
    {"header": "Residual rating", "formula": "=XLOOKUP([@[Residual score]],tblRiskBands[Min score],tblRiskBands[Rating],\"Invalid\",-1)"},
    {"header": "Owner"}, {"header": "Status"},
    {"header": "Identified", "format": F["date"]}, {"header": "Next review", "format": F["date"]},
]
risk_rows = [[r["id"], r["projectId"], None, r["title"], r["category"], r["cause"], r["consequence"], r["likelihood"], r["impact"], None, None,
              r["mitigation"], r["residualLikelihood"], r["residualImpact"], None, None, people[r["ownerId"]], r["status"],
              dt(r["identifiedDate"]), dt(r["reviewDate"])] for r in DB["risks"]]
last, _ = add_table(ws_risk, 4, 0, "tblRisks", risk_cols, risk_rows)
ws_risk.set_column("A:C", 10); ws_risk.set_column("D:D", 44); ws_risk.set_column("E:E", 13); ws_risk.set_column("F:G", 34)
ws_risk.set_column("H:K", 10); ws_risk.set_column("L:L", 44); ws_risk.set_column("M:P", 11); ws_risk.set_column("Q:Q", 20); ws_risk.set_column("R:T", 12)
rating_cf(ws_risk, f"K6:K{last + 1}")
rating_cf(ws_risk, f"P6:P{last + 1}")
for c in ("H", "I", "M", "N"):
    ws_risk.data_validation(f"{c}6:{c}{last + 1}", {"validate": "integer", "criteria": "between", "minimum": 1, "maximum": 5,
                                                    "error_title": "Invalid value", "error_message": "Use a whole number from 1 (very low) to 5 (very high)."})
ws_risk.data_validation(f"R6:R{last + 1}", {"validate": "list", "source": "=listRiskStatus"})
ws_risk.freeze_panes(5, 4)

# =========================================================================
# Issues, Change Requests, Actions
# =========================================================================
banner(ws_iss, "Issue register", 10)
ws_iss.write("A2", "Issue register", F["title"])
ws_iss.write("A3", "An issue has already happened (a risk might happen).", F["subtitle"])
iss_cols = [{"header": "Issue ID"}, {"header": "Project ID"}, {"header": "Title"}, {"header": "Root cause"}, {"header": "Severity"}, {"header": "Status"},
            {"header": "Raised", "format": F["date"]}, {"header": "Target", "format": F["date"]}, {"header": "Resolved", "format": F["date"]},
            {"header": "Days open", "formula": "=IF([@Resolved]<>\"\",[@Resolved]-[@Raised],AsOfDate-[@Raised])"},
            {"header": "Past target", "formula": "=IF(AND([@Resolved]=\"\",[@Target]<AsOfDate),\"Yes\",\"No\")"}]
iss_rows = [[i["id"], i["projectId"], i["title"], i["rootCause"], i["severity"], i["status"], dt(i["raisedDate"]), dt(i["targetDate"]), dt(i["resolvedDate"]), None, None] for i in DB["issues"]]
last, _ = add_table(ws_iss, 4, 0, "tblIssues", iss_cols, iss_rows)
ws_iss.set_column("A:B", 11); ws_iss.set_column("C:D", 42); ws_iss.set_column("E:K", 12)
rating_cf(ws_iss, f"E6:E{last + 1}")
ws_iss.conditional_format(f"K6:K{last + 1}", {"type": "cell", "criteria": "==", "value": '"Yes"', "format": cf["red"]})

banner(ws_cr, "Change requests", 12)
ws_cr.write("A2", "Change requests", F["title"])
ws_cr.write("A3", "Workflow: Draft → Submitted → Under Review → Approved / Rejected (also Returned for Revision, Withdrawn, Implemented).", F["subtitle"])
cr_cols = [{"header": "CR ID"}, {"header": "Project ID"}, {"header": "Type"}, {"header": "Title"}, {"header": "Status"},
           {"header": "Cost impact", "format": F["eur"]}, {"header": "Schedule impact (days)"},
           {"header": "Submitted", "format": F["date"]}, {"header": "Decision", "format": F["date"]},
           {"header": "Lead time (days)", "formula": "=IF(AND([@Submitted]<>\"\",[@Decision]<>\"\"),[@Decision]-[@Submitted],\"\")"},
           {"header": "Waiting (days)", "formula": "=IF(OR([@Status]=\"Submitted\",[@Status]=\"Under Review\"),AsOfDate-[@Submitted],\"\")"},
           {"header": "Pending decision", "formula": "=IF(OR([@Status]=\"Submitted\",[@Status]=\"Under Review\"),\"Yes\",\"No\")"}]
cr_rows = [[c["id"], c["projectId"], c["type"], c["title"], c["status"], c["costImpact"], c["scheduleImpactDays"], dt(c["submittedDate"]), dt(c["decisionDate"]), None, None, None] for c in DB["changeRequests"]]
last, _ = add_table(ws_cr, 4, 0, "tblChangeRequests", cr_cols, cr_rows)
ws_cr.set_column("A:C", 14); ws_cr.set_column("D:D", 52); ws_cr.set_column("E:E", 20); ws_cr.set_column("F:L", 14)
ws_cr.conditional_format(f"L6:L{last + 1}", {"type": "cell", "criteria": "==", "value": '"Yes"', "format": cf["amber"]})

banner(ws_act, "Action tracker", 10)
ws_act.write("A2", "Action tracker", F["title"])
ws_act.write("A3", "Actions from meetings, risks, issues, stage gates and change requests.", F["subtitle"])
act_cols = [{"header": "Action ID"}, {"header": "Project ID"}, {"header": "Action"}, {"header": "Source"}, {"header": "Owner"},
            {"header": "Due", "format": F["date"]}, {"header": "Status"}, {"header": "Completed", "format": F["date"]},
            {"header": "Overdue", "formula": "=IF(AND([@Status]<>\"Done\",[@Due]<AsOfDate),\"Yes\",\"No\")"},
            {"header": "Days to due", "formula": "=IF([@Status]=\"Done\",\"\",[@Due]-AsOfDate)"}]
act_rows = [[a["id"], a["projectId"], a["title"], a["source"], people[a["ownerId"]], dt(a["dueDate"]), a["status"], dt(a["completedDate"]), None, None] for a in DB["actions"]]
last, _ = add_table(ws_act, 4, 0, "tblActions", act_cols, act_rows)
ws_act.set_column("A:B", 11); ws_act.set_column("C:C", 50); ws_act.set_column("D:D", 15); ws_act.set_column("E:E", 20); ws_act.set_column("F:J", 12)
ws_act.data_validation(f"G6:G{last + 1}", {"validate": "list", "source": "=listActionStatus"})
ws_act.conditional_format(f"I6:I{last + 1}", {"type": "cell", "criteria": "==", "value": '"Yes"', "format": cf["red"]})

# =========================================================================
# Equipment
# =========================================================================
banner(ws_eq, "Equipment register", 12)
ws_eq.write("A2", "Equipment register", F["title"])
ws_eq.write("A3", "Moulding capacity = cavities × 3600 / cycle time (s). Fictional machines and manufacturers.", F["subtitle"])
eq_cols = [{"header": "Equipment ID"}, {"header": "Site ID"}, {"header": "Type"}, {"header": "Area"}, {"header": "Status"}, {"header": "Manufacturer"},
           {"header": "Installed", "format": F["date"]}, {"header": "Cavities"}, {"header": "Cycle time (s)"},
           {"header": "Design capacity per hour", "format": F["int"]}, {"header": "Unit"},
           {"header": "Calculated capacity per hour", "format": F["int"],
            "formula": "=IF([@Type]=\"Injection Moulding Machine\",[@Cavities]*3600/[@[Cycle time (s)]],[@[Design capacity per hour]])"},
           {"header": "Related project"}]
eq_rows = [[e["id"], e["siteId"], e["type"], e["area"], e["status"], e["manufacturer"], dt(e["installedDate"]), e.get("cavities"), e.get("cycleTimeS"),
            e["designCapacityPerHour"], e["capacityUnit"], None, e.get("relatedProjectId")] for e in DB["equipment"]]
last, _ = add_table(ws_eq, 4, 0, "tblEquipment", eq_cols, eq_rows)
ws_eq.set_column("A:B", 13); ws_eq.set_column("C:D", 34); ws_eq.set_column("E:F", 24); ws_eq.set_column("G:M", 14)
ws_eq.freeze_panes(5, 1)

banner(ws_eqm, "Equipment monthly data", 12)
ws_eqm.write("A2", "Equipment monthly performance", F["title"])
ws_eqm.write("A3", "Monthly hours and output per equipment. Source for the Power Query 'qSiteEquipmentMonthly' (see 'Equipment Summary').", F["subtitle"])
eqm_cols = [{"header": "Equipment ID"}, {"header": "Month", "format": F["month"]}, {"header": "Planned hours"}, {"header": "Run hours"},
            {"header": "Planned downtime hours"}, {"header": "Unplanned downtime hours"}, {"header": "Blocked hours"},
            {"header": "Output"}, {"header": "Design output"}, {"header": "Rejects"}, {"header": "Unit"},
            {"header": "Availability", "format": F["pct"], "formula": "=IF([@[Planned hours]]=0,\"N/A\",[@[Run hours]]/[@[Planned hours]])"},
            {"header": "Capacity utilisation", "format": F["pct"], "formula": "=IF([@[Design output]]=0,\"N/A\",[@Output]/[@[Design output]])"}]
eqm_rows = [[m["equipmentId"], dt(m["month"]), m["plannedHours"], m["runHours"], m["plannedDowntimeHours"], m["unplannedDowntimeHours"], m["blockedHours"],
             m["output"], m["designOutput"], m["rejects"], m["unit"], None, None] for m in DB["equipmentMetrics"]]
add_table(ws_eqm, 4, 0, "tblEquipmentMonthly", eqm_cols, eqm_rows, "Table Style Light 9")
ws_eqm.set_column("A:A", 14); ws_eqm.set_column("B:M", 13)
ws_eqm.freeze_panes(5, 1)

# =========================================================================
# Material Flow (PRJ-001 calculator)
# =========================================================================
case = DB["caseStudy"]["params"]
mo = case["moulding"]
st = {s["key"]: s for s in case["stages"]}
ws = ws_flow
banner(ws, "Material Flow Lab - PRJ-001 Automated Conveyor Upgrade", 12)
ws.write("A2", "Material flow capacity model", F["title"])
ws.write("A3", f'{case["area"]} at the Central Europe Manufacturing Center (fictional). Level 1 analytical model: throughput = smallest effective capacity in the serial line.', F["subtitle"])
ws.set_column("A:A", 40); ws.set_column("B:D", 21); ws.set_column("E:E", 4); ws.set_column("F:F", 34); ws.set_column("G:K", 15)

ws.write("A5", "Inputs", F["h2"]); ws.write("B5", "As-Is", F["h2"]); ws.write("C5", "To-Be", F["h2"]); ws.write("D5", "Unit", F["h2"])
inputs = [
    ("Moulding machines in Hall 2", mo["machinesAfterExpansion"], mo["machinesAfterExpansion"], "machines", "input"),
    ("Cavities per mould", mo["cavities"], mo["cavities"], "elements/shot", "input"),
    ("Cycle time", mo["cycleTimeS"], mo["cycleTimeS"], "seconds", "input_dec"),
    ("Moulding availability", mo["availability"], mo["availability"], "share", "input_pct"),
    ("Scrap rate", mo["scrapRate"], mo["scrapRate"], "share", "input_pct"),
    ("Elements per box", case["boxSize"], case["boxSize"], "elements", "input"),
    ("Conveyor design capacity", st["conveyor"]["designCapacity"], st["conveyor"]["toBeDesignCapacity"], "boxes/h", "input"),
    ("Conveyor availability", st["conveyor"]["availability"], st["conveyor"]["toBeAvailability"], "share", "input_pct"),
    ("Sorting design capacity", st["sorting"]["designCapacity"], st["sorting"]["designCapacity"], "boxes/h", "input"),
    ("Sorting availability", st["sorting"]["availability"], st["sorting"]["availability"], "share", "input_pct"),
    ("Buffer & packaging design capacity", st["packaging"]["designCapacity"], st["packaging"]["designCapacity"], "boxes/h", "input"),
    ("Buffer & packaging availability", st["packaging"]["availability"], st["packaging"]["availability"], "share", "input_pct"),
    ("Outbound buffer size", case["bufferCapacityBoxes"], case["bufferCapacityBoxes"], "boxes", "input"),
]
r0 = 5
names = ["Machines", "Cavities", "CycleTime", "MouldAvail", "Scrap", "BoxSize", "ConvCap", "ConvAvail", "SortCap", "SortAvail", "PackCap", "PackAvail", "Buffer"]
for i, (label, a, b, unit, fmt) in enumerate(inputs):
    r = r0 + i
    ws.write(r, 0, label, F["label"])
    ws.write(r, 1, a, F[fmt]); ws.write(r, 2, b, F[fmt]); ws.write(r, 3, unit, F["label"])
    wb.define_name(f"AsIs_{names[i]}", f"='Material Flow'!$B${r + 1}")
    wb.define_name(f"ToBe_{names[i]}", f"='Material Flow'!$C${r + 1}")
ws.data_validation(f"B6:C{r0 + len(inputs)}", {"validate": "decimal", "criteria": ">=", "value": 0,
                                                "error_title": "Invalid input", "error_message": "Inputs cannot be negative."})
ws.data_validation("B9:C10", {"validate": "decimal", "criteria": "between", "minimum": 0, "maximum": 1, "error_message": "Enter a share between 0% and 100%."})
ws.data_validation("B13:C13", {"validate": "decimal", "criteria": "between", "minimum": 0, "maximum": 1, "error_message": "Enter a share between 0% and 100%."})
ws.data_validation("B15:C15", {"validate": "decimal", "criteria": "between", "minimum": 0, "maximum": 1, "error_message": "Enter a share between 0% and 100%."})
ws.data_validation("B17:C17", {"validate": "decimal", "criteria": "between", "minimum": 0, "maximum": 1, "error_message": "Enter a share between 0% and 100%."})

ws.write("A20", "Results", F["h2"]); ws.write("B20", "As-Is", F["h2"]); ws.write("C20", "To-Be", F["h2"]); ws.write("D20", "Change", F["h2"])
results = [
    ("Good elements per hour from moulding", "={p}_Machines*{p}_Cavities*3600/{p}_CycleTime*{p}_MouldAvail*(1-{p}_Scrap)", "calc_int", "Elements"),
    ("Moulding output (input to transport)", "=IF({p}_BoxSize=0,0,{c}21/{p}_BoxSize)", "calc", "Input"),
    ("Conveyor effective capacity", "={p}_ConvCap*{p}_ConvAvail", "calc", "Conv"),
    ("Sorting effective capacity", "={p}_SortCap*{p}_SortAvail", "calc", "Sort"),
    ("Buffer & packaging effective capacity", "={p}_PackCap*{p}_PackAvail", "calc", "Pack"),
    ("System throughput", "=MIN({c}22:{c}25)", "out", "Throughput"),
    ("Bottleneck", "=IF({c}22<=MIN({c}23:{c}25),\"Moulding (no transport constraint)\",XLOOKUP(MIN({c}23:{c}25),{c}23:{c}25,{{\"Conveyor transport\";\"Sorting\";\"Buffer & packaging\"}}))", "out_txt", "Bottleneck"),
    ("Transport shortfall", "=MAX(0,{c}22-{c}26)", "calc", "Shortfall"),
    ("Hours until buffer is full", "=IF({c}28>0,{p}_Buffer/{c}28,\"No shortfall\")", "calc", "FillHours"),
    ("Conveyor utilisation", "=IF({c}23=0,\"N/A\",{c}26/{c}23)", "calc_pct", "ConvUtil"),
    ("Sorting utilisation", "=IF({c}24=0,\"N/A\",{c}26/{c}24)", "calc_pct", "SortUtil"),
    ("Moulding blocked share of run time", "=IF({c}22=0,0,{c}28/{c}22)", "calc_pct", "Blocked"),
]
for i, (label, formula, fmt, nm) in enumerate(results):
    r = 20 + i
    ws.write(r, 0, label, F["label"] if fmt not in ("out", "out_txt") else F["bold"])
    for c_i, (col_letter, prefix) in enumerate((("B", "AsIs"), ("C", "ToBe"))):
        ws.write_formula(r, 1 + c_i, formula.format(p=prefix, c=col_letter), F[fmt])
        wb.define_name(f"{prefix}_{nm}", f"='Material Flow'!${col_letter}${r + 1}")
    if nm in ("Input", "Conv", "Sort", "Pack", "Throughput", "Shortfall"):
        ws.write_formula(r, 3, f"=C{r + 1}-B{r + 1}", F["calc"])
ws.write_formula("D26", "=IF(B26=0,\"N/A\",C26/B26-1)", F["out_pct"])
ws.write("E26", "← throughput improvement", F["note1"])
ws.write("A33", "Units: boxes per hour unless stated otherwise.", F["note1"])
ws.merge_range("A34:D37", "Why not a bigger conveyor? Throughput can never exceed what moulding produces. In the To-Be case the conveyor has headroom, "
               "so the limit moves back to moulding. Increasing conveyor capacity further adds cost but no output. Sorting becomes the next constraint "
               "if moulding grows again.", F["note"])
ws.conditional_format("B23:C25", {"type": "formula", "criteria": "=B23=MIN(B$22:B$25)", "format": cf["red"]})

# Sensitivity block (filled as an Excel What-if Data Table by enhance_workbook.py)
ws.write("F5", "What-if: To-Be conveyor design capacity", F["h2"])
ws.write("F6", "Conveyor design capacity (boxes/h)", F["th"]); ws.write("G6", "Throughput", F["th"]); ws.write("H6", "Shortfall", F["th"]); ws.write("I6", "Conveyor utilisation", F["th"])
ws.write_formula("G7", "=ToBe_Throughput", F["calc"]); ws.write_formula("H7", "=ToBe_Shortfall", F["calc"]); ws.write_formula("I7", "=ToBe_ConvUtil", F["calc_pct"])
ws.write("F7", "(current To-Be inputs)", F["note1"])
for _r in range(7, 20):
    ws.write_blank(_r, 6, None, F["num1"]); ws.write_blank(_r, 7, None, F["num1"]); ws.write_blank(_r, 8, None, F["pct"])
sens_caps = list(range(80, 201, 10))
for i, cap in enumerate(sens_caps):
    ws.write_number(7 + i, 5, cap, F["calc_int"])
ws.write(8 + len(sens_caps), 5, "Excel What-If Data Table: each row substitutes the To-Be conveyor design capacity (cell C12).", F["note1"])
wb.define_name("SensConveyorRange", f"='Material Flow'!$F$7:$I${7 + len(sens_caps)}")

chart = wb.add_chart({"type": "bar"})
chart.add_series({"name": "As-Is", "categories": "='Material Flow'!$A$22:$A$25", "values": "='Material Flow'!$B$22:$B$25", "fill": {"color": "#94A3B8"}, "gap": 60})
chart.add_series({"name": "To-Be", "categories": "='Material Flow'!$A$22:$A$25", "values": "='Material Flow'!$C$22:$C$25", "fill": {"color": YELLOW}, "border": {"color": "#B8860B"}})
chart.set_title({"name": "Capacity per stage (boxes/h)", "name_font": {"size": 11, "color": MIDNIGHT}})
chart.set_x_axis({"num_format": "0", "major_gridlines": {"visible": True, "line": {"color": "#E2E8F0"}}})
chart.set_y_axis({"reverse": True})
chart.set_legend({"position": "bottom"})
chart.set_size({"width": 620, "height": 300})
ws.insert_chart("F23", chart)

# =========================================================================
# Business Case
# =========================================================================
bc = case["businessCase"]
ws = ws_bc
banner(ws, "Investment business case - PRJ-001", 12)
ws.write("A2", "Investment business case", F["title"])
ws.write("A3", "Illustrative calculation with hypothetical assumptions. Not a validated investment recommendation.", F["subtitle"])
ws.set_column("A:A", 42); ws.set_column("B:D", 16); ws.set_column("E:E", 3); ws.set_column("F:F", 26); ws.set_column("G:Q", 12)
ws.write("A5", "Assumptions", F["h2"])
scen = ["Conservative", "Expected", "Optimistic"]
for i, s in enumerate(scen):
    ws.write(4, 1 + i, s, F["h2"])
assume = [
    ("Initial investment (year 0)", "investment", "input_eur"),
    ("Annual operating hours", "operatingHours", "input"),
    ("Contribution margin per box", "contributionPerBox", "input_dec"),
    ("Other annual savings", "otherSavings", "input_eur"),
    ("Additional annual operating cost", "extraOpex", "input_eur"),
    ("Asset lifetime (years)", "lifetimeYears", "input"),
    ("Discount rate", "discountRate", "input_pct"),
]
for i, (label, key, fmt) in enumerate(assume):
    r = 5 + i
    ws.write(r, 0, label, F["label"])
    for j, s in enumerate(scen):
        params = {**{k: v for k, v in bc.items() if k != "scenarios"}, **bc["scenarios"][s]}
        ws.write(r, 1 + j, params[key], F[fmt])
ws.data_validation("B11:D11", {"validate": "integer", "criteria": "between", "minimum": 1, "maximum": 10, "error_message": "Lifetime must be 1-10 years (cash flow table covers 10 years)."})
ws.data_validation("B12:D12", {"validate": "decimal", "criteria": "between", "minimum": 0, "maximum": 0.5, "error_message": "Discount rate must be 0-50%."})
ws.write("A13", "Recovered throughput (from Material Flow)", F["label"])
for j in range(3):
    ws.write_formula(12, 1 + j, "=ToBe_Throughput-AsIs_Throughput", F["calc"])
ws.write("A15", "Results", F["h2"])
res = [
    ("Additional boxes per year", "={c}13*{c}7", "calc_int"),
    ("Additional annual contribution", "={c}16*{c}8", "calc_eur"),
    ("Net annual benefit", "={c}17+{c}9-{c}10", "out_eur"),
    ("Simple payback", "=IF({c}18>0,{c}6/{c}18,\"N/A - no positive benefit\")", "out_yrs"),
    ("ROI over lifetime (undiscounted)", "=IF({c}6=0,\"N/A\",({c}18*{c}11-{c}6)/{c}6)", "out_pct"),
    ("Net present value", "=NPV({c}12,{c}25:{c}34)-{c}6", "out_eur"),
]
for i, (label, formula, fmt) in enumerate(res):
    r = 15 + i
    ws.write(r, 0, label, F["bold"] if fmt.startswith("out") else F["label"])
    for j, c in enumerate("BCD"):
        ws.write_formula(r, 1 + j, formula.format(c=c), F[fmt])
ws.write("A23", "Cash flows (years 1-10)", F["h2"])
for y in range(1, 11):
    r = 23 + y
    ws.write(r, 0, f"Year {y}", F["label"])
    for j, c in enumerate("BCD"):
        ws.write_formula(r, 1 + j, f"=IF({y}<={c}$11,{c}$18,0)", F["calc_eur"])
ws.merge_range("A36:D38", "Payback = investment / net annual benefit. NPV discounts net benefits at the end of each year. Benefits only exist while the "
         "conveyor is the bottleneck: they assume the moulding expansion (PRJ-002) is completed.", F["note"])
wb.define_name("BC_ContributionExpected", "='Business Case'!$C$8")
wb.define_name("BC_HoursExpected", "='Business Case'!$C$7")
wb.define_name("BC_NPVExpected", "='Business Case'!$C$21")

# 2-variable sensitivity grid (filled by an Excel Data Table)
ws.write("F5", "NPV sensitivity (Expected scenario)", F["h2"])
ws.write("F6", "Rows: contribution per box  ·  Columns: operating hours per year", F["note1"])
_mfmt = wb.add_format({"num_format": '€ #,##0.0,,"M";[Red]-€ #,##0.0,,"M"', "align": "center"})
for _r in range(7, 13):
    for _c in range(6, 12):
        ws.write_blank(_r, _c, None, _mfmt)
ws.write_formula("F7", "=BC_NPVExpected", F["calc_eur"])
hours = [4500, 5000, 5500, 6000, 6500, 7000]
contribs = [4.5, 5.5, 6.5, 7.5, 8.5, 9.5]
for j, h in enumerate(hours):
    ws.write_number(6, 6 + j, h, F["th"])
for i, cval in enumerate(contribs):
    ws.write_number(7 + i, 5, cval, wb.add_format({"bold": True, "num_format": "€ 0.00", "bg_color": "#E2E8F0"}))
ws.conditional_format("G8:L13", {"type": "3_color_scale", "min_color": "#FEE2E2", "mid_color": "#FEF9C3", "max_color": "#DCFCE7"})
ws.write("F15", "Excel What-If Data Table: row input = hours (C7), column input = contribution per box (C8).", F["note1"])

chart = wb.add_chart({"type": "column"})
chart.add_series({"name": "Net present value", "categories": "='Business Case'!$B$5:$D$5", "values": "='Business Case'!$B$21:$D$21",
                  "points": [{"fill": {"color": "#94A3B8"}}, {"fill": {"color": YELLOW}}, {"fill": {"color": "#16A34A"}}],
                  "data_labels": {"value": True, "num_format": '€ #,##0.0,,"M"'}})
chart.set_title({"name": "NPV by scenario", "name_font": {"size": 11, "color": MIDNIGHT}})
chart.set_legend({"none": True})
chart.set_y_axis({"num_format": '€ #,##0.0,,"M"', "major_gridlines": {"visible": True, "line": {"color": "#E2E8F0"}}})
chart.set_size({"width": 560, "height": 300})
ws.insert_chart("F18", chart)

# =========================================================================
# Risk Matrix (5x5 heatmap)
# =========================================================================
ws = ws_rm
banner(ws, "Risk matrix (open risks)", 10)
ws.write("A2", "Risk heatmap", F["title"])
ws.write("A3", "Count of open and mitigating risks by likelihood and impact. Choose a site to filter.", F["subtitle"])
ws.write("A5", "Site", F["label"])
ws.write("B5", "All", F["input"])
ws.data_validation("B5", {"validate": "list", "source": "=listSites"})
ws.set_column("A:A", 18); ws.set_column("B:G", 13)
ws.write("A7", "Likelihood ↓ / Impact →", F["note"])
for i in range(1, 6):
    ws.write(6, 1 + i, i, F["th"])
for li in range(5, 0, -1):
    r = 7 + (5 - li)
    ws.write(r, 1, li, F["th"])
    ws.set_row(r, 34)
    for im in range(1, 6):
        formula = (f'=COUNTIFS(tblRisks[Likelihood],{li},tblRisks[Impact],{im},tblRisks[Status],"<>Closed",'
                   f'tblRisks[Site ID],IF($B$5="All","*",$B$5))')
        score = li * im
        color = "#DCFCE7" if score < 5 else "#FEF3C7" if score < 12 else "#FFEDD5" if score < 20 else "#FEE2E2"
        ws.write_formula(r, 1 + im, formula, wb.add_format({"bg_color": color, "align": "center", "valign": "vcenter", "font_size": 14,
                                                            "bold": True, "border": 2, "border_color": "#FFFFFF", "num_format": '0;-0;""'}))
ws.write("B13", "", F["label"])
ws.write("A14", "Legend", F["bold"])
for i, (txt, color) in enumerate((("Low 1-4", "#DCFCE7"), ("Medium 5-11", "#FEF3C7"), ("High 12-19", "#FFEDD5"), ("Critical 20-25", "#FEE2E2"))):
    ws.write(13, 2 + i, txt, wb.add_format({"bg_color": color, "font_size": 9, "align": "center"}))
ws.write("I5", "Open critical risks", F["h2"])
for _j, _h in enumerate(["Risk ID", "Project", "Title", "Score", "Owner"]):
    ws.write(5, 8 + _j, _h, F["th"])
ws.set_column("I:J", 10); ws.set_column("K:K", 48); ws.set_column("L:L", 7); ws.set_column("M:M", 20)
ws.write_dynamic_array_formula("I7:I7", fut(
    '=_xlfn.LET(_xlpm.f,FILTER(_xlfn.HSTACK(tblRisks[Risk ID],tblRisks[Project ID],tblRisks[Title],tblRisks[Score],tblRisks[Owner]),'
    '(tblRisks[Rating]="Critical")*(tblRisks[Status]<>"Closed")*(IF($B$5="All",1,tblRisks[Site ID]=$B$5)),"No open critical risks"),'
    '_xlfn.SORTBY(_xlpm.f,_xlfn.CHOOSECOLS(_xlpm.f,4),-1))'))

# =========================================================================
# Dashboard
# =========================================================================
ws = ws_dash
banner(ws, "Executive portfolio dashboard", 16)
ws.write("A2", "Manufacturing portfolio dashboard", F["title"])
ws.write("A3", "BrickWorks Manufacturing Group (fictional)  ·  All values are calculated from the data sheets", F["subtitle"])
ws.merge_range("K5:N5", "", F["asof"])
ws.write_formula("K5", "=AsOfDate", F["asof"])
ws.set_row(7, 30)
ws.set_row(10, 30)
ws.set_column("A:A", 2); ws.set_column("B:Q", 13)
ws.write("B5", "Site", F["label"]); ws.write("C5", "All", F["input"])
ws.write("E5", "Category", F["label"]); ws.merge_range("F5:G5", "All", F["input"])
ws.data_validation("C5", {"validate": "list", "source": "=listSites"})
ws.data_validation("F5", {"validate": "list", "source": "=listCategories"})
wb.define_name("selSite", "=Dashboard!$C$5")
wb.define_name("selCat", "=Dashboard!$F$5")
S = 'IF(selSite="All","*",selSite)'
C = 'IF(selCat="All","*",selCat)'
kpis = [
    ("Active projects", f'=COUNTIFS(tblProjects[Site ID],{S},tblProjects[Category],{C},tblProjects[Phase],"<>Closed",tblProjects[Phase],"<>Cancelled",tblProjects[Phase],"<>On Hold")', "kpi_value"),
    ("Need attention", f'=COUNTIFS(tblProjects[Site ID],{S},tblProjects[Category],{C},tblProjects[Health],"Critical")+COUNTIFS(tblProjects[Site ID],{S},tblProjects[Category],{C},tblProjects[Health],"Delayed")+COUNTIFS(tblProjects[Site ID],{S},tblProjects[Category],{C},tblProjects[Health],"At Risk")', "kpi_value"),
    ("Approved budget", f'=SUMIFS(tblProjects[Budget],tblProjects[Site ID],{S},tblProjects[Category],{C})', "kpi_eur"),
    ("Actual cost", f'=SUMIFS(tblProjects[Actual cost],tblProjects[Site ID],{S},tblProjects[Category],{C})', "kpi_eur"),
    ("Forecast at completion", f'=SUMIFS(tblProjects[Forecast at completion],tblProjects[Site ID],{S},tblProjects[Category],{C})', "kpi_eur"),
    ("Budget variance", "=H8-L8", "kpi_eur"),
    ("Open critical risks", f'=SUMIFS(tblProjects[Open critical risks],tblProjects[Site ID],{S},tblProjects[Category],{C})', "kpi_value"),
    ("Overdue milestones", f'=SUMIFS(tblProjects[Overdue milestones],tblProjects[Site ID],{S},tblProjects[Category],{C})', "kpi_value"),
]
positions = [(6, 1), (6, 3), (6, 7), (6, 9), (6, 11), (6, 13), (9, 1), (9, 3)]
# place budget KPIs so formula references are stable: Approved budget H8, Forecast L8
positions = [(6, 1), (6, 3), (6, 7), (6, 9), (6, 11), (6, 13), (6, 5), (9, 1)]
for (label, formula, fmt), (r, c) in zip(kpis, positions):
    ws.merge_range(r, c, r, c + 1, label, F["kpi_label"])
    ws.merge_range(r + 1, c, r + 1, c + 1, "", F[fmt])
    ws.write_formula(r + 1, c, formula, F[fmt])
ws.merge_range(9, 3, 9, 4, "Pending change requests", F["kpi_label"])
ws.merge_range(10, 3, 10, 4, "", F["kpi_value"])
ws.write_formula(10, 3, '=SUMPRODUCT((tblChangeRequests[Pending decision]="Yes")*ISNUMBER(MATCH(tblChangeRequests[Project ID],'
                 'FILTER(tblProjects[Project ID],(tblProjects[Site ID]=IF(selSite="All",tblProjects[Site ID],selSite))*(tblProjects[Category]=IF(selCat="All",tblProjects[Category],selCat)),"none"),0)))',
                 F["kpi_value"])
ws.merge_range(9, 5, 9, 6, "Overdue actions", F["kpi_label"])
ws.merge_range(10, 5, 10, 6, "", F["kpi_value"])
ws.write_formula(10, 5, '=SUMPRODUCT((tblActions[Overdue]="Yes")*ISNUMBER(MATCH(tblActions[Project ID],'
                 'FILTER(tblProjects[Project ID],(tblProjects[Site ID]=IF(selSite="All",tblProjects[Site ID],selSite))*(tblProjects[Category]=IF(selCat="All",tblProjects[Category],selCat)),"none"),0)))',
                 F["kpi_value"])
ws.merge_range(9, 7, 9, 8, "Spent of budget", F["kpi_label"])
ws.merge_range(10, 7, 10, 8, "", F["kpi_pct"])
ws.write_formula(10, 7, "=IF(H8=0,\"N/A\",J8/H8)", F["kpi_pct"])
ws.conditional_format("N8", {"type": "cell", "criteria": "<", "value": 0, "format": wb.add_format({"font_color": RED})})

# Attention list (dynamic array)
ws.write("B13", "Projects requiring management attention", F["h2"])
for j, h in enumerate(["Project ID", "Project", "Site", "Health", "Variance", "Why"]):
    ws.write(13, 1 + j * (1 if j < 2 else 1), h, F["th"])
ws.set_row(13, 18)
ws.write_dynamic_array_formula("B15:B15", fut(
    '=_xlfn.LET(_xlpm.m,(tblProjects[Site ID]=IF(selSite="All",tblProjects[Site ID],selSite))*(tblProjects[Category]=IF(selCat="All",tblProjects[Category],selCat))'
    '*((tblProjects[Health]="Critical")+(tblProjects[Health]="Delayed")+(tblProjects[Health]="At Risk")),'
    '_xlpm.rank,XMATCH(tblProjects[Health],{"Critical","Delayed","At Risk","On Track","Not applicable"}),'
    '_xlpm.why,IF(tblProjects[Open critical risks]>0,tblProjects[Open critical risks]&" critical risk(s); ","")&IF(tblProjects[Overdue milestones]>0,tblProjects[Overdue milestones]&" overdue milestone(s); ","")&IF(tblProjects[Variance share]<0,"forecast "&TEXT(-tblProjects[Variance share],"0%")&" over budget",""),'
    '_xlpm.t,_xlfn.HSTACK(tblProjects[Project ID],tblProjects[Project],tblProjects[Site ID],tblProjects[Health],tblProjects[Budget variance],_xlpm.why),'
    '_xlfn.SORTBY(FILTER(_xlpm.t,_xlpm.m,"No projects need attention"),FILTER(_xlpm.rank,_xlpm.m,1),1))'))
ws.set_column("C:C", 36)
ws.set_column("G:G", 46)
for _r in range(14, 40):
    ws.write_blank(_r, 5, None, F["eur"])
health_cf(ws, "E15:E40")
ws.conditional_format("F15:F40", {"type": "cell", "criteria": "<", "value": 0, "format": cf["neg"]})

# Summary blocks feeding the charts (to the right)
ws.write("S5", "Chart data (calculated)", F["h2"])
ws.write("S6", "Site", F["th"]); ws.write("T6", "Budget", F["th"]); ws.write("U6", "Forecast", F["th"]); ws.write("V6", "Actual", F["th"])
for i, s in enumerate(DB["sites"]):
    r = 6 + i
    ws.write(r, 18, s["id"])
    ws.write_formula(r, 19, f'=SUMIFS(tblProjects[Budget],tblProjects[Site ID],S{r + 1},tblProjects[Category],{C})', F["eur"])
    ws.write_formula(r, 20, f'=SUMIFS(tblProjects[Forecast at completion],tblProjects[Site ID],S{r + 1},tblProjects[Category],{C})', F["eur"])
    ws.write_formula(r, 21, f'=SUMIFS(tblProjects[Actual cost],tblProjects[Site ID],S{r + 1},tblProjects[Category],{C})', F["eur"])
ws.write("S14", "Health", F["th"]); ws.write("T14", "Projects", F["th"])
for i, h in enumerate(["On Track", "At Risk", "Delayed", "Critical"]):
    ws.write(14 + i, 18, h)
    ws.write_formula(14 + i, 19, f'=COUNTIFS(tblProjects[Health],S{15 + i},tblProjects[Site ID],{S},tblProjects[Category],{C})')
ws.write("S20", "Month", F["th"]); ws.write("T20", "Spend", F["th"])
months = []
y, m = 2025, 12
for _ in range(12):
    months.append(date(y, m, 1))
    m += 1
    if m == 13:
        y, m = y + 1, 1
for i, mm in enumerate(months):
    r = 20 + i
    ws.write_datetime(r, 18, mm, F["month"])
    ws.write_formula(r, 19, f'=SUMIFS(tblCosts[Amount],tblCosts[Month],S{r + 1},tblCosts[Site ID],{S},tblCosts[Category],{C})', F["eur"])
ws.set_column("S:V", 12)

ch = wb.add_chart({"type": "column"})
ch.add_series({"name": "Approved budget", "categories": "=Dashboard!$S$7:$S$12", "values": "=Dashboard!$T$7:$T$12", "fill": {"color": "#CBD5E1"}})
ch.add_series({"name": "Forecast at completion", "categories": "=Dashboard!$S$7:$S$12", "values": "=Dashboard!$U$7:$U$12", "fill": {"color": MIDNIGHT}})
ch.add_series({"name": "Actual cost", "categories": "=Dashboard!$S$7:$S$12", "values": "=Dashboard!$V$7:$V$12", "fill": {"color": YELLOW}})
ch.set_title({"name": "Budget, forecast and actual cost by site", "name_font": {"size": 11, "color": MIDNIGHT}})
ch.set_y_axis({"num_format": '€ #,##0,,"M"', "major_gridlines": {"visible": True, "line": {"color": "#E2E8F0"}}})
ch.set_legend({"position": "bottom"})
ch.set_size({"width": 620, "height": 290})
ws.insert_chart("I13", ch)

ch2 = wb.add_chart({"type": "bar"})
ch2.add_series({"name": "Projects", "categories": "=Dashboard!$S$15:$S$18", "values": "=Dashboard!$T$15:$T$18",
                "points": [{"fill": {"color": GREEN}}, {"fill": {"color": AMBER}}, {"fill": {"color": "#EA580C"}}, {"fill": {"color": RED}}],
                "data_labels": {"value": True}})
ch2.set_title({"name": "Project health", "name_font": {"size": 11, "color": MIDNIGHT}})
ch2.set_legend({"none": True})
ch2.set_y_axis({"reverse": True})
ch2.set_size({"width": 400, "height": 250})
ws.insert_chart("B30", ch2)

ch3 = wb.add_chart({"type": "line"})
ch3.add_series({"name": "Monthly spend", "categories": "=Dashboard!$S$21:$S$32", "values": "=Dashboard!$T$21:$T$32",
                "line": {"color": MIDNIGHT, "width": 2.25}, "marker": {"type": "circle", "size": 5, "fill": {"color": YELLOW}, "border": {"color": MIDNIGHT}}})
ch3.set_title({"name": "Monthly project expenditure", "name_font": {"size": 11, "color": MIDNIGHT}})
ch3.set_y_axis({"num_format": '€ #,##0,"k"', "major_gridlines": {"visible": True, "line": {"color": "#E2E8F0"}}})
ch3.set_x_axis({"num_format": "mmm yy"})
ch3.set_legend({"none": True})
ch3.set_size({"width": 620, "height": 250})
ws.insert_chart("I30", ch3)
ws.activate()

# =========================================================================
# KPI + Data dictionary
# =========================================================================
banner(ws_kpi, "KPI dictionary", 6)
ws_kpi.write("A2", "KPI dictionary", F["title"])
ws_kpi.write("A3", "One definition per KPI, used the same way in this workbook, Power BI and the web app.", F["subtitle"])
kpi_rows = [
    ["Active projects", "Projects that are not Closed, Cancelled or On Hold.", "COUNT(projects WHERE phase NOT IN (Closed, Cancelled, On Hold))", "Projects", "Count", "Weekly", "Portfolio Manager"],
    ["Budget variance", "Approved budget minus forecast at completion. Negative = forecast overrun.", "Budget − FAC", "Projects", "EUR", "Weekly", "Financial Controller"],
    ["Variance share", "Budget variance relative to the approved budget.", "(Budget − FAC) / Budget; N/A when budget = 0", "Projects", "%", "Weekly", "Financial Controller"],
    ["Spent share", "Actual cost relative to the approved budget.", "Actual cost / Budget; N/A when budget = 0", "Projects, Costs", "%", "Weekly", "Financial Controller"],
    ["Forecast at completion (FAC)", "Expected total cost when the project is finished.", "Actual cost + estimate to complete", "Projects", "EUR", "Monthly", "Project Manager"],
    ["Milestone status", "Completed if an actual date exists; Overdue if the planned date is before the reporting date; otherwise Upcoming.", "See Milestones[Status]", "Milestones", "Status", "Weekly", "Project Assistant"],
    ["Days late", "Completed: actual − planned. Overdue: reporting date − planned.", "Date difference in calendar days", "Milestones", "Days", "Weekly", "Project Assistant"],
    ["Risk score", "Likelihood × impact on a 5 × 5 scale.", "L × I", "Risks", "1-25", "Weekly", "Risk owner"],
    ["Risk rating", "Low 1-4, Medium 5-11, High 12-19, Critical 20-25.", "XLOOKUP(score, bands, ratings, , -1)", "Risks, Config", "Band", "Weekly", "Project Manager"],
    ["Project health", "Critical: forecast ≥10% over budget, planned end passed, or a milestone >30 days late. Delayed: any overdue milestone. At Risk: forecast ≥3% over budget or an open critical risk. Otherwise On Track. Not applicable for Closed/Cancelled/On Hold.", "Rules in Projects[Rule health]", "Projects, Milestones, Risks", "Status", "Weekly", "Portfolio Manager"],
    ["Approval lead time", "Calendar days between submission and decision of a change request.", "Decision date − submitted date", "Change requests", "Days", "Monthly", "PMO"],
    ["Equipment availability", "Share of planned production time the equipment was running.", "Run hours / planned hours", "Equipment monthly", "%", "Monthly", "Maintenance Lead"],
    ["Capacity utilisation", "Actual output relative to design output in planned hours.", "Output / design output", "Equipment monthly", "%", "Monthly", "Production Manager"],
    ["Throughput", "Boxes per hour leaving the serial line.", "MIN(effective capacity of each stage, moulding output)", "Material Flow", "boxes/h", "On demand", "Material Handling Engineer"],
    ["Transport shortfall", "Moulding output that transport cannot move.", "MAX(0, input − throughput)", "Material Flow", "boxes/h", "On demand", "Material Handling Engineer"],
    ["Simple payback", "Years until the investment is recovered by net annual benefit.", "Investment / net annual benefit; N/A when benefit ≤ 0", "Business Case", "Years", "Per business case", "Financial Controller"],
    ["Net present value", "Discounted net benefits minus investment.", "NPV(rate, years 1..n) − investment", "Business Case", "EUR", "Per business case", "Financial Controller"],
]
add_table(ws_kpi, 4, 0, "tblKPI", [{"header": h} for h in ["KPI", "Definition", "Formula", "Source", "Unit", "Frequency", "Business owner"]], kpi_rows)
ws_kpi.set_column("A:A", 26); ws_kpi.set_column("B:C", 60, F["text"]); ws_kpi.set_column("D:G", 18)

banner(ws_dd, "Data dictionary", 6)
ws_dd.write("A2", "Data dictionary", F["title"])
ws_dd.write("A3", "Tables in this workbook. Grain = what one row represents.", F["subtitle"])
dd_rows = [
    ["tblProjects", "Projects", "One project", "Project ID", "Master record for the portfolio; calculated columns for variance, risk and milestone counts and rule-based health."],
    ["tblMilestones", "Milestones", "One milestone of one project", "Milestone ID", "Planned and actual dates; status and days late calculated."],
    ["tblCosts", "Costs", "One cost transaction", "Transaction ID", "Actual expenditure; sums to Projects[Actual cost]."],
    ["tblRisks", "Risks", "One risk", "Risk ID", "Inherent and residual scoring with validated 1-5 scales."],
    ["tblIssues", "Issues", "One issue", "Issue ID", "Problems that already happened."],
    ["tblChangeRequests", "Change Requests", "One change request", "CR ID", "Workflow status, impact and approval lead time."],
    ["tblActions", "Actions", "One action", "Action ID", "Follow-up actions with due dates."],
    ["tblEquipment", "Equipment", "One equipment unit or system", "Equipment ID", "Registry with design capacity."],
    ["tblEquipmentMonthly", "Equipment Data", "One equipment × one month", "Equipment ID + Month", "Hours, output and rejects per month."],
    ["tblSites / tblPeople", "Config", "One site / one person", "Site ID / Person ID", "Reference data (fictional)."],
    ["qSiteEquipmentMonthly", "Equipment Summary", "One site × equipment type × month", "Site + Type + Month", "Power Query aggregation of tblEquipmentMonthly joined to tblEquipment."],
]
add_table(ws_dd, 4, 0, "tblDataDictionary", [{"header": h} for h in ["Table", "Sheet", "Grain", "Key", "Description"]], dd_rows)
ws_dd.set_column("A:D", 24); ws_dd.set_column("E:E", 80, F["text"])

# =========================================================================
# Start
# =========================================================================
ws = ws_start
ws.set_column("A:A", 3); ws.set_column("B:B", 26); ws.set_column("C:C", 90)
ws.merge_range("B2:C2", "BrickOps — Manufacturing Portfolio Analysis", F["title"])
ws.merge_range("B3:C3", "Advanced Excel workbook for project managers and project assistants. Part of the BrickOps Project Support Kit.", F["subtitle"])
ws.write("B5", "How to use", F["h2"]); ws.write("C5", "", F["h2"])
steps = [
    "1. Dashboard: pick a site and a category (yellow cells). KPIs, charts and the attention list update automatically.",
    "2. Material Flow: change the yellow inputs to test a material handling scenario (As-Is vs To-Be). Scenario Manager holds three saved scenarios.",
    "3. Business Case: compare Conservative / Expected / Optimistic assumptions. The NPV grid is an Excel What-If Data Table.",
    "4. Risk Matrix: 5 × 5 heatmap of open risks with a site filter and a dynamic list of critical risks.",
    "5. Cost Analysis: PivotTable + PivotChart with slicers. Equipment Summary: Power Query output (Data → Refresh All).",
    "6. Data sheets (grey tabs) are Excel Tables. Add rows at the bottom; formulas and dashboards extend automatically.",
]
for i, s in enumerate(steps):
    ws.merge_range(5 + i, 1, 5 + i, 2, s, F["text"])
ws.write("B13", "Colour legend", F["h2"]); ws.write("C13", "", F["h2"])
for i, (fmt, txt) in enumerate((("legend_input", "Input — you may change these values"), ("legend_calc", "Calculation — formula, do not overwrite"),
                                 ("legend_out", "Key output"), ("legend_data", "Imported data — Excel Tables"))):
    ws.write(13 + i, 1, "", F[fmt]); ws.write(13 + i, 2, txt, F["text"])
ws.write("B19", "Sheets", F["h2"]); ws.write("C19", "", F["h2"])
desc = {
    "Dashboard": "Executive KPIs, attention list, budget/forecast and spend charts", "Material Flow": "Capacity model for PRJ-001 with bottleneck and buffer analysis",
    "Business Case": "Payback, ROI, NPV for three scenarios + sensitivity", "Risk Matrix": "5 × 5 heatmap of open risks",
    "Cost Analysis": "PivotTable, PivotChart and slicers (cost by month and site)", "Equipment Summary": "Power Query: site × equipment type × month",
    "Scenario Summary": "Scenario Manager report for the material flow scenarios",
    "Projects": "Portfolio master data and calculated columns", "Milestones": "Milestones with calculated status",
    "Costs": "Cost transactions", "Risks": "Risk register", "Issues": "Issue register", "Change Requests": "Change requests and approval lead time",
    "Actions": "Action tracker", "Equipment": "Equipment register", "Equipment Data": "Monthly equipment performance",
    "KPI Dictionary": "KPI definitions and formulas", "Data Dictionary": "Tables, grain and keys", "Config": "Reporting date, thresholds, lists, sites, people",
}
order = ["Dashboard", "Material Flow", "Business Case", "Risk Matrix", "Cost Analysis", "Equipment Summary", "Scenario Summary", "Projects", "Milestones", "Costs",
         "Risks", "Issues", "Change Requests", "Actions", "Equipment", "Equipment Data", "KPI Dictionary", "Data Dictionary", "Config"]
for i, name in enumerate(order):
    ws.write_url(19 + i, 1, f"internal:'{name}'!A1", F["link"], name)
    ws.write(19 + i, 2, desc[name], F["text"])
ws.write("B40", "Disclaimer", F["h2"]); ws.write("C40", "", F["h2"])
ws.merge_range("B41:C43", "BrickOps is an independent software engineering portfolio project. All organisations, manufacturing scenarios, project records "
               "and datasets are fictional and created for demonstration purposes. BrickOps is not affiliated with or endorsed by the LEGO Group. "
               "Calculations are simplified, illustrative models.", F["note"])
ws.write_formula("B45", "=AsOfDate", F["asof"])
ws.write("C45", f'Synthetic dataset, seed {DB["meta"]["seed"]}', F["note1"])

wb.close()
print(f"wrote {OUT}")
