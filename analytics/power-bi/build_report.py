"""Report pages for the BrickOps Power BI project, written in the PBIR (enhanced report) format.

Each page is a list of visuals described with small helpers below; build_powerbi.py calls write_report().
"""

from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report"
PAGE_W, PAGE_H = 1280, 720
M = "_Measures"


# ---------------------------------------------------------------------------
# Field and query helpers
# ---------------------------------------------------------------------------
def measure(name: str) -> dict:
    return {"Measure": {"Expression": {"SourceRef": {"Entity": M}}, "Property": name}}


def column(table: str, name: str) -> dict:
    return {"Column": {"Expression": {"SourceRef": {"Entity": table}}, "Property": name}}


def proj(field: dict, display: str | None = None) -> dict:
    kind = "Measure" if "Measure" in field else "Column"
    ent = field[kind]["Expression"]["SourceRef"]["Entity"]
    prop = field[kind]["Property"]
    p = {"field": field, "queryRef": f"{ent}.{prop}", "nativeQueryRef": prop}
    if display:
        p["displayName"] = display
    return p


def lit(v) -> dict:
    if isinstance(v, bool):
        return {"expr": {"Literal": {"Value": "true" if v else "false"}}}
    if isinstance(v, (int, float)):
        return {"expr": {"Literal": {"Value": f"{v}D"}}}
    return {"expr": {"Literal": {"Value": f"'{v}'"}}}


def color(hex_: str) -> dict:
    return {"solid": {"color": lit(hex_)}}


def in_filter(name: str, table: str, col: str, values: list[str]) -> dict:
    return {
        "name": name,
        "field": column(table, col),
        "type": "Categorical",
        "filter": {
            "Version": 2,
            "From": [{"Name": "t", "Entity": table, "Type": 0}],
            "Where": [{"Condition": {"In": {
                "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": col}}],
                "Values": [[{"Literal": {"Value": f"'{v}'"}}] for v in values]}}}],
        },
    }


class Page:
    def __init__(self, name: str, display: str, subtitle: str):
        self.name, self.display, self.subtitle = name, display, subtitle
        self.visuals: list[dict] = []
        self._z = 0
        self.header()

    # -- generic -------------------------------------------------------------
    def add(self, vtype: str, x, y, w, h, roles: dict | None = None, title: str | None = None, objects: dict | None = None,
            sort: tuple[dict, str] | None = None, filters: list[dict] | None = None, container: dict | None = None) -> dict:
        self._z += 1
        name = f"{self.name}_v{self._z:02d}"
        visual: dict = {"visualType": vtype}
        if roles:
            visual["query"] = {"queryState": {role: {"projections": ps} for role, ps in roles.items()}}
            if sort:
                visual["query"]["sortDefinition"] = {"sort": [{"field": sort[0], "direction": sort[1]}], "isDefaultSort": False}
        if objects:
            visual["objects"] = objects
        vco = dict(container or {})
        if title:
            vco["title"] = [{"properties": {"show": lit(True), "text": lit(title)}}]
        if vco:
            visual["visualContainerObjects"] = vco
        v = {"$schema": f"{SCHEMA}/definition/visualContainer/1.0.0/schema.json", "name": name,
             "position": {"x": x, "y": y, "z": self._z * 100, "width": w, "height": h, "tabOrder": self._z * 100},
             "visual": visual}
        if filters:
            v["filterConfig"] = {"filters": filters}
        self.visuals.append(v)
        return v

    def text(self, x, y, w, h, runs: list[tuple[str, dict]]):
        paragraphs = [{"textRuns": [{"value": t, "textStyle": style}]} for t, style in runs]
        return self.add("textbox", x, y, w, h, objects={"general": [{"properties": {"paragraphs": paragraphs}}]},
                        container={"background": [{"properties": {"show": lit(False)}}], "border": [{"properties": {"show": lit(False)}}]})

    def header(self):
        self.add("shape", 0, 0, PAGE_W, 6, objects={"shape": [{"properties": {"tileShape": lit("rectangle")}}],
                                                     "fill": [{"properties": {"fillColor": color("#FFCE32"), "transparency": lit(0)}}],
                                                     "outline": [{"properties": {"show": lit(False)}}]})
        self.text(24, 12, 840, 72, [
            (self.display, {"fontFamily": "Segoe UI Semibold", "fontSize": "18pt", "color": "#141C26"}),
            (self.subtitle, {"fontFamily": "Segoe UI", "fontSize": "10pt", "color": "#475569"}),
        ])
        self.text(24, 692, 1000, 24, [("Fictional data · BrickOps portfolio project · Not affiliated with or endorsed by the LEGO Group",
                                       {"fontFamily": "Segoe UI", "fontSize": "8pt", "color": "#64748B"})])

    # -- typed helpers -------------------------------------------------------
    def card(self, x, y, w, h, m: str, label: str):
        return self.add("card", x, y, w, h, {"Values": [proj(measure(m), label)]},
                        objects={"labels": [{"properties": {"fontSize": lit(22)}}],
                                 "categoryLabels": [{"properties": {"show": lit(True), "fontSize": lit(10)}}]})

    def slicer(self, x, y, w, h, table: str, col: str, title: str):
        return self.add("slicer", x, y, w, h, {"Values": [proj(column(table, col))]}, title=title,
                        objects={"data": [{"properties": {"mode": lit("Dropdown")}}], "header": [{"properties": {"show": lit(False)}}]})

    def table(self, x, y, w, h, fields: list[tuple[dict, str | None]], title: str, sort=None, filters=None):
        return self.add("tableEx", x, y, w, h, {"Values": [proj(f, d) for f, d in fields]}, title=title, sort=sort, filters=filters)

    def chart(self, vtype, x, y, w, h, category: tuple[dict, str | None], values: list[tuple[dict, str | None]], title: str,
              series: tuple[dict, str | None] | None = None, sort=None, filters=None, objects=None):
        roles = {"Category": [proj(*category)], "Y": [proj(f, d) for f, d in values]}
        if series:
            roles["Series"] = [proj(*series)]
        return self.add(vtype, x, y, w, h, roles, title=title, sort=sort, filters=filters, objects=objects)


def pages() -> list[Page]:
    out = []

    # 1 Executive overview ---------------------------------------------------
    p = Page("executive", "Executive Overview", "Portfolio status for project managers and the steering committee · as of 11 Dec 2026")
    p.slicer(880, 10, 180, 70, "DimSite", "Site", "Site")
    p.slicer(1076, 10, 180, 70, "DimProject", "Category", "Category")
    kpis = [("Active Projects", "Active projects"), ("Projects Needing Attention", "Need attention"), ("Open Critical Risks", "Open critical risks"),
            ("Approved Budget", "Approved budget"), ("Forecast at Completion", "Forecast at completion"), ("Budget Variance %", "Budget variance %")]
    for i, (m_, label) in enumerate(kpis):
        p.card(24 + i * 206, 92, 194, 96, m_, label)
    p.chart("clusteredBarChart", 24, 204, 600, 236, (column("DimSite", "Site"), None),
            [(measure("Approved Budget"), "Budget"), (measure("Forecast at Completion"), "Forecast")], "Budget vs forecast by site")
    p.chart("donutChart", 640, 204, 300, 236, (column("DimProject", "Health"), None), [(measure("Projects"), "Projects")], "Projects by health")
    p.chart("clusteredColumnChart", 956, 204, 300, 236, (column("DimProject", "Phase"), None), [(measure("Projects"), "Projects")], "Projects by phase")
    p.table(24, 456, 1232, 230, [(column("DimProject", "Project"), "Project"),
                                 (column("DimSite", "Site"), "Site"), (column("DimProject", "Health"), "Health"),
                                 (column("DimProject", "Phase"), "Phase"), (column("DimProject", "ProjectManager"), "Project manager"),
                                 (measure("Budget Variance %"), "Variance %"), (measure("Open Critical Risks"), "Critical risks"),
                                 (measure("Milestones Overdue"), "Overdue milestones")],
            "Projects needing attention", sort=(measure("Budget Variance %"), "Ascending"),
            filters=[in_filter("fHealth", "DimProject", "Health", ["Critical", "Delayed", "At Risk"])])
    out.append(p)

    # 2 Schedule -------------------------------------------------------------
    p = Page("schedule", "Schedule & Milestones", "Milestone delivery against plan · stage gates are milestones flagged IsGate")
    p.slicer(1076, 10, 180, 70, "DimSite", "Site", "Site")
    for i, (m_, label) in enumerate([("Milestone Completion %", "Completion %"), ("On-Time Milestone %", "On time %"),
                                     ("Milestones Overdue", "Overdue milestones"), ("Average Days Late", "Average days late")]):
        p.card(24 + i * 311, 92, 299, 96, m_, label)
    p.chart("clusteredColumnChart", 24, 204, 740, 250, (column("DimDate", "Month Start"), "Month"),
            [(measure("Milestones"), "Planned"), (measure("Milestones Completed"), "Completed")], "Milestones by planned month",
            filters=[{"name": "fYear", "field": column("DimDate", "Year"), "type": "Categorical",
                      "filter": {"Version": 2, "From": [{"Name": "d", "Entity": "DimDate", "Type": 0}],
                                 "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": "Year"}}],
                                                                 "Values": [[{"Literal": {"Value": "2026L"}}], [{"Literal": {"Value": "2027L"}}]]}}}]}}])
    p.chart("clusteredBarChart", 780, 204, 476, 250, (column("DimProject", "Project"), None), [(measure("Average Days Late"), "Avg days late")],
            "Average delay by project", sort=(measure("Average Days Late"), "Descending"))
    p.table(24, 470, 1232, 216, [(column("FactMilestone", "ProjectKey"), "Project"), (column("FactMilestone", "Milestone"), "Milestone"),
                                 (column("FactMilestone", "IsGate"), "Gate"), (column("FactMilestone", "PlannedDate"), "Planned"),
                                 (column("FactMilestone", "Status"), "Status"), (column("FactMilestone", "DaysLate"), "Days late")],
            "Overdue and upcoming milestones", sort=(column("FactMilestone", "PlannedDate"), "Ascending"),
            filters=[in_filter("fStatus", "FactMilestone", "Status", ["Overdue", "Upcoming"])])
    out.append(p)

    # 3 Finance --------------------------------------------------------------
    p = Page("finance", "Financial Performance", "Actual cost, forecast at completion and approved change requests (EUR)")
    p.slicer(880, 10, 180, 70, "DimSite", "Site", "Site")
    p.slicer(1076, 10, 180, 70, "DimProject", "Category", "Category")
    for i, (m_, label) in enumerate([("Approved Budget", "Approved budget"), ("Actual Cost", "Actual cost"), ("Forecast at Completion", "Forecast at completion"),
                                     ("Budget Variance", "Variance"), ("Spent %", "Budget spent"), ("Change Request Cost Impact", "Approved CR impact")]):
        p.card(24 + i * 206, 92, 194, 96, m_, label)
    p.chart("lineChart", 24, 204, 600, 250, (column("DimDate", "Month Start"), "Month"), [(measure("Actual Cost to Date"), "Cumulative actual cost")],
            "Cumulative actual cost", filters=[{"name": "fRange", "field": column("DimDate", "Date"), "type": "Advanced",
                                                "filter": {"Version": 2, "From": [{"Name": "d", "Entity": "DimDate", "Type": 0}],
                                                           "Where": [{"Condition": {"And": {
                                                               "Left": {"Comparison": {"ComparisonKind": 2, "Left": {"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": "Date"}},
                                                                                       "Right": {"Literal": {"Value": "datetime'2025-01-01T00:00:00'"}}}},
                                                               "Right": {"Comparison": {"ComparisonKind": 4, "Left": {"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": "Date"}},
                                                                                        "Right": {"Literal": {"Value": "datetime'2026-12-31T00:00:00'"}}}}}}}]}}])
    p.chart("clusteredBarChart", 640, 204, 616, 250, (column("FactCost", "CostCategory"), "Cost category"), [(measure("Actual Cost"), "Actual cost")],
            "Actual cost by category", sort=(measure("Actual Cost"), "Descending"))
    p.table(24, 470, 1232, 216, [(column("DimProject", "Project"), "Project"),
                                 (measure("Approved Budget"), "Budget"), (measure("Actual Cost"), "Actual"), (measure("Forecast at Completion"), "Forecast"),
                                 (measure("Budget Variance"), "Variance"), (measure("Budget Variance %"), "Variance %"), (measure("Spent %"), "Spent %")],
            "Budget by project", sort=(measure("Budget Variance"), "Ascending"))
    out.append(p)

    # 4 Risk & governance ----------------------------------------------------
    p = Page("governance", "Risk & Governance", "Open risks, issues and change requests · risk score = likelihood × impact")
    p.slicer(1076, 10, 180, 70, "DimSite", "Site", "Site")
    for i, (m_, label) in enumerate([("Open Risks", "Open risks"), ("Open Critical Risks", "Critical risks"), ("Average Open Risk Score", "Avg risk score"),
                                     ("Open Issues", "Open issues"), ("Pending Change Requests", "Pending CRs"), ("Average Approval Lead Time (days)", "CR lead time (days)")]):
        p.card(24 + i * 206, 92, 194, 96, m_, label)
    p.add("pivotTable", 24, 204, 420, 250, {"Rows": [proj(column("FactRisk", "Likelihood"))], "Columns": [proj(column("FactRisk", "Impact"))],
                                             "Values": [proj(measure("Open Risks"), "Open risks")]}, title="Risk heatmap: likelihood (rows) × impact (columns)")
    p.chart("clusteredBarChart", 460, 204, 380, 250, (column("FactRisk", "Category"), "Category"), [(measure("Open Risks"), "Open risks")],
            "Open risks by category", sort=(measure("Open Risks"), "Descending"))
    p.chart("clusteredColumnChart", 856, 204, 400, 250, (column("FactChangeRequest", "Status"), "Status"),
            [(measure("Change Requests"), "Change requests")], "Change requests by status", sort=(measure("Change Requests"), "Descending"))
    p.table(24, 470, 1232, 216, [(column("FactRisk", "RiskKey"), "Risk"), (column("FactRisk", "ProjectKey"), "Project"), (column("FactRisk", "Title"), "Title"),
                                 (column("FactRisk", "Score"), "Score"), (column("FactRisk", "Rating"), "Rating"), (column("FactRisk", "Owner"), "Owner"),
                                 (column("FactRisk", "Status"), "Status")],
            "Open high and critical risks", sort=(column("FactRisk", "Score"), "Descending"),
            filters=[in_filter("fRating", "FactRisk", "Rating", ["Critical", "High"]), in_filter("fOpen", "FactRisk", "Status", ["Open", "Mitigating"])])
    out.append(p)

    # 5 Equipment & material handling ----------------------------------------
    p = Page("equipment", "Equipment & Material Handling", "Monthly equipment data Dec 2025 – Nov 2026 · Hall 2 blocking shows the conveyor bottleneck (PRJ-001)")
    p.slicer(880, 10, 180, 70, "DimSite", "Site", "Site")
    p.slicer(1076, 10, 180, 70, "DimEquipment", "EquipmentType", "Equipment type")
    for i, (m_, label) in enumerate([("Availability %", "Availability"), ("Capacity Utilisation %", "Capacity utilisation"),
                                     ("Unplanned Downtime Hours", "Unplanned downtime (h)"), ("Blocked Hours", "Blocked hours"), ("Reject Rate %", "Reject rate")]):
        p.card(24 + i * 248, 92, 236, 96, m_, label)
    p.chart("lineChart", 24, 204, 600, 250, (column("DimDate", "Month Start"), "Month"), [(measure("Blocked Hours"), "Blocked hours")],
            "Blocked moulding hours per month", filters=[in_filter("fArea", "DimEquipment", "Area", ["Moulding Hall 2"])])
    p.chart("lineChart", 640, 204, 616, 250, (column("DimDate", "Month Start"), "Month"), [(measure("Capacity Utilisation %"), "Utilisation")],
            "Hall 2 conveyor CEM-CNV-02: capacity utilisation per month", filters=[in_filter("fConv", "DimEquipment", "EquipmentKey", ["CEM-CNV-02"])])
    p.table(24, 470, 1232, 216, [(column("DimEquipment", "EquipmentKey"), "Equipment"), (column("DimEquipment", "EquipmentType"), "Type"),
                                 (column("DimEquipment", "Area"), "Area"), (column("DimEquipment", "Status"), "Status"),
                                 (column("DimEquipment", "DesignCapacityPerHour"), "Design capacity / h"), (column("DimEquipment", "CapacityUnit"), "Unit"),
                                 (measure("Availability %"), "Availability"), (measure("Capacity Utilisation %"), "Utilisation"), (measure("Blocked Hours"), "Blocked h")],
            "Material handling equipment", sort=(measure("Capacity Utilisation %"), "Descending"),
            filters=[in_filter("fType", "DimEquipment", "EquipmentType",
                               ["Conveyor System", "Sorting System", "Material Buffer", "AGV System", "AMR System", "Automated Storage and Retrieval System"])])
    out.append(p)
    return out


def write_report(report_dir: Path, theme: dict) -> list[str]:
    if report_dir.exists():
        shutil.rmtree(report_dir)
    d = report_dir / "definition"
    (report_dir / "StaticResources" / "RegisteredResources").mkdir(parents=True)
    (report_dir / "StaticResources" / "RegisteredResources" / "BrickOps.theme.json").write_text(json.dumps(theme, indent=2), encoding="utf-8")
    (report_dir / "definition.pbir").write_text(json.dumps({
        "$schema": f"{SCHEMA}/definitionProperties/2.0.0/schema.json", "version": "4.0",
        "datasetReference": {"byPath": {"path": "../BrickOps.SemanticModel"}}}, indent=2), encoding="utf-8")
    d.mkdir(parents=True)
    (d / "version.json").write_text(json.dumps({"$schema": f"{SCHEMA}/definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"}, indent=2), encoding="utf-8")
    (d / "report.json").write_text(json.dumps({
        "$schema": f"{SCHEMA}/definition/report/1.0.0/schema.json",
        "themeCollection": {"customTheme": {"name": "BrickOps.theme.json", "reportVersionAtImport": "5.59", "type": "RegisteredResources"}},
        "resourcePackages": [{"name": "RegisteredResources", "type": "RegisteredResources",
                              "items": [{"name": "BrickOps.theme.json", "path": "BrickOps.theme.json", "type": "CustomTheme"}]}],
        "layoutOptimization": "None",
        "settings": {"useStylableVisualContainerHeader": True, "defaultDrillFilterOtherVisuals": True, "allowChangeFilterTypes": True,
                     "useEnhancedTooltips": True},
    }, indent=2), encoding="utf-8")
    ps = pages()
    (d / "pages").mkdir()
    (d / "pages" / "pages.json").write_text(json.dumps({"$schema": f"{SCHEMA}/definition/pagesMetadata/1.0.0/schema.json",
                                                        "pageOrder": [p.name for p in ps], "activePageName": os.environ.get("BRICKOPS_PBI_ACTIVE_PAGE", ps[0].name)}, indent=2), encoding="utf-8")
    for p in ps:
        pd = d / "pages" / p.name
        (pd / "visuals").mkdir(parents=True)
        (pd / "page.json").write_text(json.dumps({"$schema": f"{SCHEMA}/definition/page/1.0.0/schema.json", "name": p.name, "displayName": p.display,
                                                  "displayOption": "FitToPage", "height": PAGE_H, "width": PAGE_W}, indent=2), encoding="utf-8")
        for v in p.visuals:
            (pd / "visuals" / v["name"]).mkdir()
            (pd / "visuals" / v["name"] / "visual.json").write_text(json.dumps(v, indent=2), encoding="utf-8")
    return [p.display for p in ps]
