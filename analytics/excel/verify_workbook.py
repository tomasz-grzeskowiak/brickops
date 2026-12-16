"""Verify the final workbook against the Python reference calculations.

Reads the values Excel cached on save (openpyxl data_only) and checks:
- no formula error values anywhere,
- material flow and business case outputs equal data/generator/calc.py results,
- the rule-based health column agrees with the dataset health for every project,
- dashboard totals equal the sums in the dataset,
- Excel-native features exist (pivots, slicers, Power Query, data tables, scenarios).
"""

from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[2]
WB = ROOT / "analytics" / "excel" / "BrickOps - Manufacturing Portfolio Analysis.xlsx"
DB = json.loads((ROOT / "data" / "output" / "brickops.json").read_text(encoding="utf-8"))

failures: list[str] = []


def check(cond: bool, msg: str) -> None:
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        failures.append(msg)


def close(a, b, tol=1e-6) -> bool:
    return a is not None and b is not None and abs(float(a) - float(b)) <= tol * max(1.0, abs(float(b)))


wb = openpyxl.load_workbook(WB, data_only=True)

errors = []
for ws in wb.worksheets:
    for row in ws.iter_rows():
        for c in row:
            if isinstance(c.value, str) and c.value.startswith("#") and c.value.rstrip("!?/0").upper() in (
                    "#NAME", "#VALUE", "#REF", "#DIV", "#N/A", "#NUM", "#NULL", "#SPILL", "#CALC"):
                errors.append(f"{ws.title}!{c.coordinate}={c.value}")
check(not errors, f"no formula errors ({len(errors)} found: {errors[:8]})")

res = DB["caseStudy"]["results"]
mf = wb["Material Flow"]
check(close(mf["B26"].value, res["asIs"]["throughput"]), f"As-Is throughput {mf['B26'].value} == {res['asIs']['throughput']:.4f}")
check(close(mf["C26"].value, res["toBe"]["throughput"]), f"To-Be throughput {mf['C26'].value} == {res['toBe']['throughput']:.4f}")
check(close(mf["B28"].value, res["asIs"]["shortfall"]), "As-Is shortfall matches")
check(close(mf["B29"].value, res["asIs"]["bufferFillHours"]), "Buffer fill hours match")
check(close(mf["D26"].value, res["improvementPct"]), f"Improvement {mf['D26'].value} == {res['improvementPct']:.4f}")
check(mf["B27"].value == "Conveyor transport", f"As-Is bottleneck = {mf['B27'].value}")
check(isinstance(mf["G8"].value, (int, float)) and isinstance(mf["G20"].value, (int, float)), "What-if data table (conveyor) has values")

bc = wb["Business Case"]
for col, name in zip("BCD", ("Conservative", "Expected", "Optimistic")):
    ref = res["businessCase"][name]
    check(close(bc[f"{col}18"].value, ref["netAnnualBenefit"]), f"{name} net benefit {bc[f'{col}18'].value:,.0f}")
    check(close(bc[f"{col}19"].value, ref["paybackYears"]), f"{name} payback {bc[f'{col}19'].value:.2f}")
    check(close(bc[f"{col}21"].value, ref["npv"]), f"{name} NPV {bc[f'{col}21'].value:,.0f} == {ref['npv']:,.0f}")
check(isinstance(bc["G8"].value, (int, float)) and isinstance(bc["L13"].value, (int, float)), "What-if data table (NPV) has values")
check(close(bc["J11"].value, bc["C21"].value) if bc["J7"].value == 6000 and bc["F11"].value == 7.5 else False,
      "NPV grid at (7.50, 6000) equals the Expected NPV")

pr = wb["Projects"]
hdr = {c.value: c.column for c in pr[5]}
mismatch = [pr.cell(r, 1).value for r in range(6, 6 + len(DB["projects"])) if pr.cell(r, hdr["Rule check"]).value != "OK"]
check(not mismatch, f"rule health agrees with dataset health (mismatches: {mismatch})")

dash = wb["Dashboard"]
check(close(dash["H8"].value, sum(p["budget"] for p in DB["projects"])), "Dashboard approved budget = sum of budgets")
check(close(dash["J8"].value, round(sum(t["amount"] for t in DB["costs"]), 2)), "Dashboard actual cost = sum of cost transactions")
active = sum(1 for p in DB["projects"] if p["phase"] not in ("Closed", "Cancelled", "On Hold"))
check(dash["B8"].value == active, f"Dashboard active projects {dash['B8'].value} == {active}")
attention = [p["id"] for p in DB["projects"] if p["health"] in ("Critical", "Delayed", "At Risk")]
listed = [dash.cell(r, 2).value for r in range(15, 15 + len(attention))]
check(sorted(listed) == sorted(attention) and listed[0] == "PRJ-006", f"Attention list {listed}")

rm = wb["Risk Matrix"]
heat = sum((rm.cell(r, c).value or 0) for r in range(8, 13) for c in range(3, 8))
open_risks = sum(1 for r in DB["risks"] if r["status"] != "Closed")
check(heat == open_risks, f"Risk heatmap total {heat} == open risks {open_risks}")

names = wb.sheetnames
for s in ("Cost Analysis", "Equipment Summary", "Scenario Summary"):
    check(s in names, f"sheet '{s}' exists")
es = wb["Equipment Summary"]
check(es.max_row > 100, f"Power Query output loaded ({es.max_row - 5} rows)")

with zipfile.ZipFile(WB) as z:
    parts = z.namelist()
check(any(p.startswith("xl/pivotTables/") for p in parts), "PivotTables present")
check(any(p.startswith("xl/slicers/") for p in parts), "Slicers present")
check(any("customXml" in p for p in parts) or "xl/connections.xml" in parts, "Power Query connection present")

print()
print("ALL CHECKS PASSED" if not failures else f"{len(failures)} CHECK(S) FAILED")
sys.exit(1 if failures else 0)
