"""Write reference results from data/generator/calc.py so the TypeScript port is tested against the Python model.

    .venv/Scripts/python web/scripts/reference.py
"""
import json
import sys
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "data" / "generator"))
from calc import BusinessCaseInput, Stage, business_case, material_flow, moulding_elements_per_hour, risk_rating  # noqa: E402

cases = []
for machines, cycle, conv, buf in [(44, 12.0, 110, 120), (32, 12.0, 110, 120), (44, 12.0, 160, 120), (56, 11.0, 160, 200), (20, 15.0, 60, 50)]:
    elements = moulding_elements_per_hour(machines, 8, cycle, 0.92, 0.015)
    stages = [Stage("conveyor", "Conveyor transport", conv, 0.95), Stage("sorting", "Sorting", 150, 0.94), Stage("packaging", "Buffer & packaging", 160, 0.96)]
    r = material_flow(elements / 800, stages, buf)
    cases.append({"input": {"machines": machines, "cavities": 8, "cycleTimeS": cycle, "availability": 0.92, "scrapRate": 0.015, "boxSize": 800,
                            "stages": [{"key": s.key, "name": s.name, "designCapacity": s.design_capacity, "availability": s.availability} for s in stages],
                            "bufferCapacity": buf},
                  "expected": {"elementsPerHour": elements, "inputRate": r.input_rate, "throughput": r.throughput, "bottleneck": r.bottleneck,
                               "shortfall": r.shortfall, "bufferFillHours": r.buffer_fill_hours, "utilisation": r.utilisation}})
bcs = []
for extra, hours, contrib, opex in [(15.1184, 6000, 7.5, 60000), (15.1184, 5000, 5.5, 75000), (2.0, 4000, 5.0, 60000), (30.0, 6800, 9.0, 50000)]:
    i = BusinessCaseInput(1_850_000, extra, hours, contrib, 0, opex, 10, 0.08)
    bcs.append({"input": asdict(i), "expected": asdict(business_case(i))})
out = {"flow": cases, "businessCase": bcs, "riskRating": {str(s): risk_rating(s) for s in range(1, 26)}}
(ROOT / "web" / "src" / "lib" / "__fixtures__" / "reference.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print("reference cases:", len(cases), len(bcs))
