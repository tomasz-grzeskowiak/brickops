"""Generate the BrickOps Power BI package from one definition of the semantic model.

Outputs (analytics/power-bi/):
  BrickOps.theme.json            report theme in BrickOps colours
  measures.dax                   all DAX measures with descriptions
  power-query/*.pq               Power Query (M) script per table
  pbip/BrickOps.pbip             Power BI Project: semantic model (model.bim) + 5 report pages (PBIR format)

Data: analytics/power-bi/data/*.csv, produced by data/generator/generate.py.
"""

from __future__ import annotations

import json
import sys
import shutil
from pathlib import Path

from build_report import write_report

HERE = Path(__file__).resolve().parent
DATA_DIR = HERE / "data"

# ---------------------------------------------------------------------------
# Tables: (name, description, [(column, type)])   type in {text, int, num, date}
# ---------------------------------------------------------------------------
TABLES = [
    ("DimSite", "One row per manufacturing site (fictional).", [
        ("SiteKey", "text"), ("Site", "text"), ("Region", "text"), ("Country", "text")]),
    ("DimProject", "One row per project. Budget and FAC are project attributes (not additive over time).", [
        ("ProjectKey", "text"), ("Project", "text"), ("ProjectName", "text"), ("SiteKey", "text"), ("Category", "text"),
        ("Priority", "text"), ("Strategic", "text"), ("Phase", "text"), ("Health", "text"), ("ProjectManager", "text"),
        ("Sponsor", "text"), ("StartDate", "date"), ("PlannedEndDate", "date"), ("ActualEndDate", "date"),
        ("Progress", "num"), ("Budget", "num"), ("ForecastAtCompletion", "num")]),
    ("DimEquipment", "One row per equipment unit or system.", [
        ("EquipmentKey", "text"), ("SiteKey", "text"), ("EquipmentType", "text"), ("Area", "text"), ("Status", "text"),
        ("Manufacturer", "text"), ("DesignCapacityPerHour", "num"), ("CapacityUnit", "text"), ("Cavities", "int"), ("CycleTimeS", "num")]),
    ("FactCost", "Grain: one cost transaction.", [
        ("TransactionKey", "text"), ("ProjectKey", "text"), ("Date", "date"), ("CostCategory", "text"), ("Amount", "num")]),
    ("FactMilestone", "Grain: one milestone of one project. Status as of the dataset date.", [
        ("MilestoneKey", "text"), ("ProjectKey", "text"), ("Milestone", "text"), ("IsGate", "text"), ("PlannedDate", "date"),
        ("ActualDate", "date"), ("Status", "text"), ("DaysLate", "int")]),
    ("FactRisk", "Grain: one risk.", [
        ("RiskKey", "text"), ("ProjectKey", "text"), ("Title", "text"), ("Category", "text"), ("Likelihood", "int"), ("Impact", "int"),
        ("Score", "int"), ("Rating", "text"), ("ResidualScore", "int"), ("Status", "text"), ("Owner", "text"),
        ("IdentifiedDate", "date"), ("ClosedDate", "date")]),
    ("FactIssue", "Grain: one issue.", [
        ("IssueKey", "text"), ("ProjectKey", "text"), ("Title", "text"), ("Severity", "text"), ("Status", "text"),
        ("RaisedDate", "date"), ("ResolvedDate", "date")]),
    ("FactChangeRequest", "Grain: one change request.", [
        ("ChangeRequestKey", "text"), ("ProjectKey", "text"), ("Type", "text"), ("Title", "text"), ("Status", "text"),
        ("CostImpact", "num"), ("ScheduleImpactDays", "int"), ("SubmittedDate", "date"), ("DecisionDate", "date"),
        ("ApprovalLeadTimeDays", "int")]),
    ("FactEquipmentMonth", "Grain: one equipment unit x one month.", [
        ("EquipmentKey", "text"), ("Month", "date"), ("PlannedHours", "num"), ("RunHours", "num"), ("PlannedDowntimeHours", "num"),
        ("UnplannedDowntimeHours", "num"), ("BlockedHours", "num"), ("Output", "num"), ("DesignOutput", "num"), ("Rejects", "num"), ("Unit", "text")]),
    ("FactProjectSnapshot", "Grain: one project x one weekly snapshot (semi-additive: use the last snapshot in a period).", [
        ("Week", "text"), ("SnapshotDate", "date"), ("ProjectKey", "text"), ("ActualCostToDate", "num"), ("MilestonesCompleted", "int"),
        ("MilestonesOverdue", "int"), ("OpenRisks", "int"), ("OpenCriticalRisks", "int")]),
]

# from column, to column, active
RELATIONSHIPS = [
    ("DimProject", "SiteKey", "DimSite", "SiteKey", True),
    ("DimEquipment", "SiteKey", "DimSite", "SiteKey", True),
    ("FactCost", "ProjectKey", "DimProject", "ProjectKey", True),
    ("FactMilestone", "ProjectKey", "DimProject", "ProjectKey", True),
    ("FactRisk", "ProjectKey", "DimProject", "ProjectKey", True),
    ("FactIssue", "ProjectKey", "DimProject", "ProjectKey", True),
    ("FactChangeRequest", "ProjectKey", "DimProject", "ProjectKey", True),
    ("FactProjectSnapshot", "ProjectKey", "DimProject", "ProjectKey", True),
    ("FactEquipmentMonth", "EquipmentKey", "DimEquipment", "EquipmentKey", True),
    ("FactCost", "Date", "DimDate", "Date", True),
    ("FactEquipmentMonth", "Month", "DimDate", "Date", True),
    ("FactProjectSnapshot", "SnapshotDate", "DimDate", "Date", True),
    ("FactMilestone", "PlannedDate", "DimDate", "Date", True),
    ("FactMilestone", "ActualDate", "DimDate", "Date", False),
    ("FactChangeRequest", "SubmittedDate", "DimDate", "Date", False),
]

DIM_DATE = """ADDCOLUMNS (
    CALENDAR ( DATE ( 2025, 1, 1 ), DATE ( 2028, 12, 31 ) ),
    "Year", YEAR ( [Date] ),
    "Quarter", "Q" & QUARTER ( [Date] ),
    "Month Number", MONTH ( [Date] ),
    "Month", FORMAT ( [Date], "mmm yyyy" ),
    "Month Start", DATE ( YEAR ( [Date] ), MONTH ( [Date] ), 1 ),
    "ISO Week", WEEKNUM ( [Date], 21 )
)"""
DIM_DATE_COLUMNS = [("Date", "dateTime"), ("Year", "int64"), ("Quarter", "string"), ("Month Number", "int64"), ("Month", "string"),
                    ("Month Start", "dateTime"), ("ISO Week", "int64")]

# (folder, name, expression, format, description) — all measures live in the _Measures table
MEASURES = [
    ("Portfolio", "Projects", "DISTINCTCOUNT ( DimProject[ProjectKey] )", "0", "Number of projects in the current filter context."),
    ("Portfolio", "Active Projects", 'CALCULATE ( [Projects], NOT DimProject[Phase] IN { "Closed", "Cancelled", "On Hold" } )', "0",
     "Projects that are not Closed, Cancelled or On Hold (KPI dictionary)."),
    ("Portfolio", "Projects Needing Attention", 'CALCULATE ( [Projects], DimProject[Health] IN { "Critical", "Delayed", "At Risk" } )', "0",
     "Projects with health Critical, Delayed or At Risk."),
    ("Portfolio", "Critical Projects", 'CALCULATE ( [Projects], DimProject[Health] = "Critical" )', "0", "Projects with health Critical."),
    ("Finance", "Approved Budget", "SUM ( DimProject[Budget] )", "\u20ac#,0", "Sum of approved project budgets."),
    ("Finance", "Forecast at Completion", "SUM ( DimProject[ForecastAtCompletion] )", "\u20ac#,0", "Actual cost + estimate to complete."),
    ("Finance", "Actual Cost", "SUM ( FactCost[Amount] )", "\u20ac#,0", "Sum of cost transactions in the filter context (time-aware)."),
    ("Finance", "Actual Cost to Date", "CALCULATE ( [Actual Cost], FILTER ( ALL ( DimDate[Date] ), DimDate[Date] <= MAX ( DimDate[Date] ) ) )",
     "\u20ac#,0", "Cumulative actual cost up to the last date in context."),
    ("Finance", "Budget Variance", "[Approved Budget] - [Forecast at Completion]", "\u20ac#,0;-\u20ac#,0",
     "Approved budget minus FAC. Negative = forecast overrun."),
    ("Finance", "Budget Variance %", "DIVIDE ( [Budget Variance], [Approved Budget] )", "0.0%;-0.0%", "Variance relative to budget; blank when budget is 0."),
    ("Finance", "Spent %", "DIVIDE ( CALCULATE ( [Actual Cost], ALL ( DimDate ) ), [Approved Budget] )", "0.0%", "Actual cost (all time) / approved budget."),
    ("Schedule", "Milestones", "COUNTROWS ( FactMilestone )", "0", "Number of milestones."),
    ("Schedule", "Milestones Completed", 'CALCULATE ( [Milestones], FactMilestone[Status] = "Completed" )', "0", "Milestones with an actual date."),
    ("Schedule", "Milestones Overdue", 'CALCULATE ( [Milestones], FactMilestone[Status] = "Overdue" )', "0", "Planned date passed, not completed."),
    ("Schedule", "Milestone Completion %", 'DIVIDE ( [Milestones Completed], CALCULATE ( [Milestones], FactMilestone[Status] <> "Cancelled" ) )',
     "0.0%", "Completed / applicable (not cancelled) milestones."),
    ("Schedule", "On-Time Milestone %", 'DIVIDE ( CALCULATE ( [Milestones Completed], FactMilestone[DaysLate] <= 0 ), [Milestones Completed] )',
     "0.0%", "Milestones completed on or before the planned date / completed milestones."),
    ("Schedule", "Average Days Late", 'CALCULATE ( AVERAGE ( FactMilestone[DaysLate] ), FactMilestone[Status] IN { "Completed", "Overdue" } )',
     "0.0", "Average delay of completed and overdue milestones (negative = early)."),
    ("Governance", "Open Risks", 'CALCULATE ( COUNTROWS ( FactRisk ), FactRisk[Status] <> "Closed" )', "0", "Risks with status Open or Mitigating."),
    ("Governance", "Open Critical Risks", 'CALCULATE ( [Open Risks], FactRisk[Rating] = "Critical" )', "0", "Open risks with score 20-25."),
    ("Governance", "Average Open Risk Score", 'CALCULATE ( AVERAGE ( FactRisk[Score] ), FactRisk[Status] <> "Closed" )', "0.0", "Mean likelihood x impact of open risks."),
    ("Governance", "Open Issues", 'CALCULATE ( COUNTROWS ( FactIssue ), FactIssue[Status] <> "Resolved" )', "0", "Issues not yet resolved."),
    ("Governance", "Change Requests", "COUNTROWS ( FactChangeRequest )", "0", "Number of change requests."),
    ("Governance", "Pending Change Requests", 'CALCULATE ( COUNTROWS ( FactChangeRequest ), FactChangeRequest[Status] IN { "Submitted", "Under Review" } )',
     "0", "Change requests waiting for a decision."),
    ("Governance", "Average Approval Lead Time (days)", "AVERAGE ( FactChangeRequest[ApprovalLeadTimeDays] )", "0.0",
     "Calendar days between submission and decision (decided requests only)."),
    ("Governance", "Change Request Cost Impact", 'CALCULATE ( SUM ( FactChangeRequest[CostImpact] ), FactChangeRequest[Status] IN { "Approved", "Implemented" } )',
     "\u20ac#,0", "Cost impact of approved and implemented change requests."),
    ("Equipment", "Planned Hours", "SUM ( FactEquipmentMonth[PlannedHours] )", "#,0", "Planned production hours."),
    ("Equipment", "Run Hours", "SUM ( FactEquipmentMonth[RunHours] )", "#,0", "Hours the equipment was running."),
    ("Equipment", "Availability %", "DIVIDE ( [Run Hours], [Planned Hours] )", "0.0%", "Run hours / planned hours."),
    ("Equipment", "Capacity Utilisation %", "DIVIDE ( SUM ( FactEquipmentMonth[Output] ), SUM ( FactEquipmentMonth[DesignOutput] ) )", "0.0%",
     "Output / design output. Compare within one equipment type (units differ between types)."),
    ("Equipment", "Unplanned Downtime Hours", "SUM ( FactEquipmentMonth[UnplannedDowntimeHours] )", "#,0", "Unplanned stop hours."),
    ("Equipment", "Blocked Hours", "SUM ( FactEquipmentMonth[BlockedHours] )", "#,0", "Hours moulding could not unload because transport was full."),
    ("Equipment", "Reject Rate %", "DIVIDE ( SUM ( FactEquipmentMonth[Rejects] ), SUM ( FactEquipmentMonth[Output] ) )", "0.00%", "Rejected / produced units."),
    ("Trends", "Snapshot Actual Cost", "VAR d = MAX ( FactProjectSnapshot[SnapshotDate] ) RETURN CALCULATE ( SUM ( FactProjectSnapshot[ActualCostToDate] ), FactProjectSnapshot[SnapshotDate] = d )",
     "\u20ac#,0", "Semi-additive: actual cost to date at the last weekly snapshot in context."),
    ("Trends", "Snapshot Open Critical Risks", "VAR d = MAX ( FactProjectSnapshot[SnapshotDate] ) RETURN CALCULATE ( SUM ( FactProjectSnapshot[OpenCriticalRisks] ), FactProjectSnapshot[SnapshotDate] = d )",
     "0", "Open critical risks at the last weekly snapshot in context."),
    ("Trends", "Snapshot Overdue Milestones", "VAR d = MAX ( FactProjectSnapshot[SnapshotDate] ) RETURN CALCULATE ( SUM ( FactProjectSnapshot[MilestonesOverdue] ), FactProjectSnapshot[SnapshotDate] = d )",
     "0", "Overdue milestones at the last weekly snapshot in context."),
]

TYPE_M = {"text": "type text", "int": "Int64.Type", "num": "type number", "date": "type date"}
TYPE_BIM = {"text": "string", "int": "int64", "num": "double", "date": "dateTime"}


def m_script(name: str, cols: list[tuple[str, str]]) -> str:
    types = ", ".join(f'{{"{c}", {TYPE_M[t]}}}' for c, t in cols)
    return (
        "let\n"
        f'    Source = Csv.Document(File.Contents(DataFolder & "\\{name}.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),\n'
        "    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),\n"
        f"    // en-US culture: the CSV files use '.' as decimal separator and ISO dates, whatever the PC locale is\n"
        f"    Typed = Table.TransformColumnTypes(Promoted, {{{types}}}, \"en-US\")\n"
        "in\n"
        "    Typed"
    )


def theme() -> dict:
    return {
        "name": "BrickOps",
        "dataColors": ["#141C26", "#FFCE32", "#2563EB", "#94A3B8", "#16A34A", "#D97706", "#DC2626", "#7C3AED", "#0EA5E9", "#475569"],
        "background": "#FFFFFF", "foreground": "#141C26", "tableAccent": "#FFCE32",
        "good": "#16A34A", "neutral": "#D97706", "bad": "#DC2626",
        "maximum": "#141C26", "center": "#FFCE32", "minimum": "#F8FAFC",
        "textClasses": {
            "callout": {"fontSize": 28, "fontFace": "Segoe UI Semibold", "color": "#141C26"},
            "title": {"fontSize": 12, "fontFace": "Segoe UI Semibold", "color": "#141C26"},
            "header": {"fontSize": 12, "fontFace": "Segoe UI Semibold", "color": "#141C26"},
            "label": {"fontSize": 10, "fontFace": "Segoe UI", "color": "#475569"},
        },
        "visualStyles": {
            "*": {"*": {
                "border": [{"show": True, "color": {"solid": {"color": "#E2E8F0"}}, "radius": 4}],
                "dropShadow": [{"show": False}],
                "padding": [{"top": 8, "bottom": 8, "left": 10, "right": 10}],
                "title": [{"fontFamily": "Segoe UI Semibold", "fontSize": 12, "fontColor": {"solid": {"color": "#141C26"}}}],
            }},
            "page": {"*": {"background": [{"color": {"solid": {"color": "#F8FAFC"}}, "transparency": 0}]}},
            "card": {"*": {"labels": [{"color": {"solid": {"color": "#141C26"}}, "fontSize": 24}],
                           "categoryLabels": [{"color": {"solid": {"color": "#64748B"}}, "fontSize": 10}],
                           "accentBar": [{"show": True, "color": {"solid": {"color": "#FFCE32"}}, "position": "Top", "width": 4}]}},
            "tableEx": {"*": {"columnHeaders": [{"backColor": {"solid": {"color": "#141C26"}}, "fontColor": {"solid": {"color": "#FFFFFF"}}}]}},
            "slicer": {"*": {"items": [{"fontColor": {"solid": {"color": "#141C26"}}}]}},
        },
    }


def model_bim(data_folder: str) -> dict:
    tables = []
    for name, desc, cols in TABLES:
        tables.append({
            "name": name, "description": desc,
            "columns": [{"name": c, "dataType": TYPE_BIM[t], "sourceColumn": c,
                         "summarizeBy": "none" if t in ("text", "date") or c.endswith("Key") or c in ("Likelihood", "Impact", "Score", "ResidualScore", "Cavities", "CycleTimeS", "DesignCapacityPerHour", "Progress", "Budget", "ForecastAtCompletion") else "sum",
                         **({"formatString": "yyyy-mm-dd"} if t == "date" else {})} for c, t in cols],
            "partitions": [{"name": name, "mode": "import", "source": {"type": "m", "expression": m_script(name, cols).split("\n")}}],
        })
        if name in ("DimProject", "DimEquipment", "DimSite"):
            tables[-1]["columns"][0]["isKey"] = True
    tables.append({
        "name": "DimDate", "description": "Calculated date table (marked as date table).", "dataCategory": "Time",
        "columns": [{"type": "calculatedTableColumn", "name": c, "dataType": t, "isNameInferred": True, "isDataTypeInferred": True,
                     "sourceColumn": f"[{c}]", "summarizeBy": "none", **({"isKey": True, "formatString": "yyyy-mm-dd"} if c == "Date" else {}),
                     **({"sortByColumn": "Month Start"} if c == "Month" else {})} for c, t in DIM_DATE_COLUMNS],
        "partitions": [{"name": "DimDate", "mode": "import", "source": {"type": "calculated", "expression": DIM_DATE.split("\n")}}],
    })
    tables.append({
        "name": "_Measures", "description": "All BrickOps measures. Definitions match the KPI dictionary.",
        "columns": [{"name": "Value", "dataType": "string", "isHidden": True, "sourceColumn": "Value"}],
        "partitions": [{"name": "_Measures", "mode": "import", "source": {"type": "m", "expression": [
            "let", '    Source = #table(type table [Value = text], {})', "in", "    Source"]}}],
        "measures": [{"name": n, "expression": e, "formatString": f, "displayFolder": folder, "description": desc}
                     for folder, n, e, f, desc in MEASURES],
    })
    rels = []
    for ft, fc, tt, tc, active in RELATIONSHIPS:
        r = {"name": f"{ft}_{fc}_{tt}_{tc}", "fromTable": ft, "fromColumn": fc, "toTable": tt, "toColumn": tc}
        if not active:
            r["isActive"] = False
        rels.append(r)
    return {
        "compatibilityLevel": 1567,
        "model": {
            "culture": "en-US",
            "defaultPowerBIDataSourceVersion": "powerBI_V3",
            "sourceQueryCulture": "en-US",
            "dataAccessOptions": {"legacyRedirects": True, "returnErrorValuesAsNull": True},
            "tables": tables,
            "relationships": rels,
            "expressions": [{"name": "DataFolder", "kind": "m", "description": "Folder with the BrickOps CSV files (analytics/power-bi/data).",
                             "expression": [f'"{data_folder}" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]']}],
            "annotations": [{"name": "PBI_QueryOrder", "value": json.dumps(["DataFolder"] + [t[0] for t in TABLES] + ["_Measures"])}],
        },
    }


def write_dax() -> str:
    lines = ["// BrickOps measures — generated by analytics/power-bi/build_powerbi.py", "// Table: _Measures. Definitions match docs/KPI_DICTIONARY.md", ""]
    lines += ["// DimDate (calculated table)", "DimDate =", DIM_DATE, ""]
    folder = None
    for f, n, e, fmt, desc in MEASURES:
        if f != folder:
            lines += [f"// ===== {f} =====", ""]
            folder = f
        lines += [f"// {desc}", f"// Format: {fmt}", f"[{n}] =", f"    {e}", ""]
    return "\n".join(lines)


PORTABLE_DATA_FOLDER = r"C:\BrickOps\analytics\power-bi\data"


def main() -> None:
    (HERE / "BrickOps.theme.json").write_text(json.dumps(theme(), indent=2), encoding="utf-8")
    (HERE / "measures.dax").write_text(write_dax(), encoding="utf-8")
    pq = HERE / "power-query"
    pq.mkdir(exist_ok=True)
    (pq / "DataFolder.pq").write_text('// Parameter: change to the folder that contains the CSV files\n"C:\\BrickOps\\analytics\\power-bi\\data" '
                                      'meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]\n', encoding="utf-8")
    for name, _, cols in TABLES:
        (pq / f"{name}.pq").write_text(m_script(name, cols) + "\n", encoding="utf-8")

    pbip = HERE / "pbip"
    if pbip.exists():
        shutil.rmtree(pbip)
    (pbip / "BrickOps.SemanticModel").mkdir(parents=True)
    (pbip / "BrickOps.pbip").write_text(json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0", "artifacts": [{"report": {"path": "BrickOps.Report"}}], "settings": {"enableAutoRecovery": True}}, indent=2), encoding="utf-8")
    (pbip / "BrickOps.SemanticModel" / "definition.pbism").write_text(json.dumps({"version": "1.0", "settings": {}}, indent=2), encoding="utf-8")
    # --local points the DataFolder parameter at this copy of the repository; the default is a neutral
    # placeholder so that no machine-specific path is committed or shipped.
    data_folder = str(DATA_DIR) if "--local" in sys.argv else PORTABLE_DATA_FOLDER
    (pbip / "BrickOps.SemanticModel" / "model.bim").write_text(json.dumps(model_bim(data_folder), indent=2), encoding="utf-8")
    page_names = write_report(pbip / "BrickOps.Report", theme())
    (pbip / ".gitignore").write_text("**/.pbi/localSettings.json\n**/.pbi/cache.abf\n", encoding="utf-8")
    print("Power BI package written; report pages:", ", ".join(page_names))


if __name__ == "__main__":
    main()
