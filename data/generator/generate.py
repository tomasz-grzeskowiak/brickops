"""Deterministic synthetic dataset for BrickOps.

Run:  python data/generator/generate.py [--seed 42]

Outputs
  data/output/brickops.json          single source of truth (web app, Excel, PowerPoint)
  analytics/power-bi/data/*.csv      star schema for Power BI

Every organisation, person, site, machine, supplier and number here is fictional.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
from datetime import date, timedelta
from pathlib import Path

from calc import (
    BusinessCaseInput,
    Stage,
    business_case,
    material_flow,
    moulding_elements_per_hour,
    risk_rating,
    risk_score,
)

ROOT = Path(__file__).resolve().parents[2]
AS_OF = date(2026, 12, 11)  # data snapshot: Friday of ISO week 50, 2026
REPORT_WEEK = "2026-W50"

# ---------------------------------------------------------------------------
# Reference data
# ---------------------------------------------------------------------------

SITES = [
    ("NMC", "Nordic Manufacturing Center", "Nordics", "Sweden", "Moulding, packaging, central warehouse"),
    ("CEM", "Central Europe Manufacturing Center", "Europe", "Poland", "High-volume moulding, sorting, packaging"),
    ("NAM", "North America Manufacturing Center", "Americas", "Canada", "Moulding, packaging, regional distribution"),
    ("APM", "Asia-Pacific Manufacturing Center", "Asia-Pacific", "Malaysia", "Moulding, sorting, packaging"),
    ("WEM", "Western Europe Manufacturing Center", "Europe", "Netherlands", "Moulding, automated packaging"),
    ("GEI", "Global Engineering & Innovation Center", "Europe", "Norway", "Process engineering, pilot lines, digital solutions"),
]

DEPARTMENTS = [
    "Manufacturing Design & Implementation", "Material Handling Systems", "Moulding", "Production",
    "Engineering", "Quality", "Maintenance", "Finance", "Procurement", "Logistics", "Sustainability",
    "Digital Solutions", "IT", "Factory Management", "Supply Chain",
]

FIRST = ["Anna", "Lukas", "Sofia", "Mateo", "Ingrid", "Kenji", "Amara", "Jonas", "Elena", "Rafael",
         "Freja", "Omar", "Hannah", "Tomas", "Priya", "Erik", "Lea", "Diego", "Nora", "Viktor",
         "Maja", "Samuel", "Aiko", "Felix", "Zofia", "Liam", "Clara", "Mikkel", "Yara", "Daniel",
         "Ines", "Noah", "Ida", "Hugo", "Leila", "Oskar", "Marta", "Ravi", "Astrid", "Pablo",
         "Emma", "Jakub", "Sara", "Theo", "Alma", "Kai", "Julia", "Arjun", "Selma", "Max"]
LAST = ["Lindqvist", "Novak", "Haugen", "Moreau", "Tanaka", "Okafor", "Brandt", "Kowalski", "Rossi",
        "Fischer", "Nilsen", "Chen", "Silva", "Jansen", "Petrov", "Larsen", "Dubois", "Kaur", "Berg",
        "Romero", "Wagner", "Hansen", "Ito", "Nowak", "Costa", "Eriksen", "Meyer", "Sato", "Holm",
        "Varga", "Kim", "Andersen", "Lopez", "Weber", "Strand", "Mendes", "Kristensen", "Yilmaz",
        "Bakker", "Sandoval", "Olsen", "Ricci", "Wójcik", "Dahl", "Martins", "Schmidt", "Lund",
        "Ahmed", "Vos", "Engel"]

# (role, department, count) — business roles, not system permissions
ROLES = [
    ("Portfolio Manager", "Manufacturing Design & Implementation", 2),
    ("Project Manager", "Manufacturing Design & Implementation", 9),
    ("Project Assistant", "Manufacturing Design & Implementation", 4),
    ("Material Handling Engineer", "Material Handling Systems", 6),
    ("Moulding Engineer", "Moulding", 5),
    ("Production Manager", "Production", 4),
    ("Quality Engineer", "Quality", 3),
    ("Maintenance Lead", "Maintenance", 3),
    ("Financial Controller", "Finance", 3),
    ("Procurement Specialist", "Procurement", 2),
    ("Logistics Planner", "Logistics", 2),
    ("Sustainability Lead", "Sustainability", 1),
    ("Digital Solutions Architect", "Digital Solutions", 2),
    ("Factory Director", "Factory Management", 6),
    ("Supply Chain Manager", "Supply Chain", 2),
]

CATEGORIES = ["Material Handling", "Moulding", "Automation", "Warehouse", "Packaging", "Digitalization",
              "Sustainability", "Quality Improvement", "Capacity Expansion", "Infrastructure", "Maintenance"]

LIFECYCLE = ["Initiation", "Planning", "Design", "Implementation", "Validation", "Handover", "Closed"]

# id, name, site, category, priority, start, planned end, budget (EUR), cost factor (FAC / budget),
# delay days (milestone slip), special state, template, strategic, short description
PROJECTS = [
    ("PRJ-001", "Automated Conveyor Upgrade", "CEM", "Material Handling", "High", "2026-02-02", "2027-03-31", 1_850_000, 1.04, 24, None, "eng", True,
     "Replace the moulding-to-sorting conveyor loop in Moulding Hall 2 to remove the transport bottleneck created by the moulding capacity expansion."),
    ("PRJ-002", "Moulding Capacity Expansion", "CEM", "Capacity Expansion", "High", "2025-10-06", "2027-04-30", 6_400_000, 0.98, 5, None, "eng", True,
     "Install 12 additional injection moulding machines in Moulding Hall 2 to meet the 2027 volume plan."),
    ("PRJ-003", "Smart Warehouse Integration", "NMC", "Warehouse", "High", "2026-05-04", "2027-09-30", 4_200_000, 1.00, 0, None, "eng", True,
     "Integrate an automated storage and retrieval system with the existing finished goods warehouse."),
    ("PRJ-004", "Autonomous Material Transport", "WEM", "Automation", "Medium", "2026-09-01", "2027-12-17", 2_300_000, 1.01, 0, None, "eng", False,
     "Pilot and roll out autonomous mobile robots for box transport between moulding and packaging."),
    ("PRJ-005", "Energy Efficiency Optimization", "NMC", "Sustainability", "Medium", "2025-11-03", "2026-12-18", 900_000, 0.95, 3, None, "eng", False,
     "Retrofit moulding machines with servo-hydraulic drives and optimise compressed air usage."),
    ("PRJ-006", "Packaging Line Modernization", "NAM", "Packaging", "High", "2026-01-12", "2026-11-27", 3_100_000, 1.14, 58, None, "eng", True,
     "Replace two end-of-life packaging lines with a modular, faster line concept."),
    ("PRJ-007", "Automated Sorting System", "APM", "Material Handling", "High", "2026-06-01", "2027-08-31", 2_750_000, 1.02, 18, None, "eng", True,
     "Introduce automated sorting of moulded elements between moulding and buffer storage."),
    ("PRJ-008", "Production Buffer Optimization", "CEM", "Material Handling", "Medium", "2025-03-03", "2025-12-19", 620_000, 0.97, 21, "Closed", "eng", False,
     "Resize and re-layout production buffers to reduce blocking and starvation between moulding and sorting."),
    ("PRJ-009", "Central Material Distribution", "APM", "Material Handling", "Medium", "2026-08-03", "2027-11-30", 3_600_000, 1.00, 0, None, "eng", False,
     "Build a central raw material distribution system feeding all moulding halls."),
    ("PRJ-010", "Predictive Maintenance Implementation", "WEM", "Digitalization", "Medium", "2026-03-02", "2027-01-29", 780_000, 1.08, 12, None, "dig", False,
     "Use machine condition data to predict failures of moulding machine hydraulics and conveyor drives."),
    ("PRJ-011", "Quality Inspection Automation", "NAM", "Quality Improvement", "High", "2025-09-01", "2026-12-23", 1_450_000, 1.03, 6, None, "eng", False,
     "Automate visual inspection of moulded elements with camera-based quality systems."),
    ("PRJ-012", "Manufacturing Data Integration", "GEI", "Digitalization", "High", "2026-02-16", "2027-06-30", 1_250_000, 1.00, 0, None, "dig", True,
     "Create a common manufacturing data layer for equipment, quality and material flow data."),
    ("PRJ-013", "High-Bay Warehouse Expansion", "NAM", "Warehouse", "Medium", "2026-11-02", "2028-03-31", 8_900_000, 1.00, 0, None, "eng", True,
     "Expand finished goods storage capacity with a new high-bay warehouse section."),
    ("PRJ-014", "Moulding Line Expansion", "APM", "Capacity Expansion", "High", "2026-04-06", "2027-10-29", 5_200_000, 1.06, 9, None, "eng", True,
     "Add a new moulding line including material supply and downstream transport."),
    ("PRJ-015", "Robotic Palletizing Implementation", "WEM", "Automation", "Medium", "2025-01-13", "2025-10-31", 1_100_000, 0.94, -5, "Closed", "eng", False,
     "Automate palletizing of finished goods cartons with collaborative robots."),
    ("PRJ-016", "Material Waste Reduction", "CEM", "Sustainability", "Medium", "2026-04-13", "2027-01-29", 410_000, 0.92, 0, None, "dig", False,
     "Reduce start-up scrap and regrind waste in moulding through standard work and data visibility."),
    ("PRJ-017", "Factory Digitalization Program", "GEI", "Digitalization", "High", "2026-07-01", "2028-06-30", 3_950_000, 1.00, 0, None, "dig", True,
     "Program-level coordination of digital tools across all manufacturing sites."),
    ("PRJ-018", "Automated Buffer Management", "NMC", "Automation", "Low", "2026-03-02", "2027-04-30", 1_300_000, 1.00, 0, "On Hold", "eng", False,
     "Automate buffer level control between moulding and packaging. On hold pending PRJ-003 design."),
    ("PRJ-019", "Production Line Relocation", "WEM", "Infrastructure", "Low", "2025-11-03", "2026-09-30", 2_100_000, 1.00, 0, "Cancelled", "eng", False,
     "Relocate two packaging lines to a new building. Cancelled after the site layout strategy changed."),
    ("PRJ-020", "Sustainable Material Processing", "GEI", "Sustainability", "Medium", "2026-10-05", "2027-12-17", 1_700_000, 1.00, 0, None, "eng", False,
     "Qualify processing of alternative raw materials on existing moulding equipment."),
    ("PRJ-021", "Global Reporting Standardization", "GEI", "Digitalization", "High", "2026-05-04", "2027-03-31", 280_000, 1.00, 0, None, "dig", True,
     "Standardize weekly project reporting, KPI definitions and reporting templates across all sites."),
    ("PRJ-022", "Project Documentation Digitalization", "GEI", "Digitalization", "Medium", "2026-06-01", "2027-02-26", 190_000, 1.05, 10, None, "dig", False,
     "Move fragmented project documentation into a standard metadata-driven document structure."),
]

# milestone templates: (name, plan fraction, phase that the milestone completes, gate?)
MILESTONES_ENG = [
    ("Project charter approved", 0.04, "Initiation", True),
    ("Business case approved", 0.14, "Planning", True),
    ("Detailed design review passed", 0.32, "Design", True),
    ("Equipment ordered", 0.42, "Implementation", False),
    ("Factory acceptance test (FAT) passed", 0.58, "Implementation", False),
    ("Installation completed", 0.76, "Implementation", True),
    ("Site acceptance test (SAT) passed", 0.90, "Validation", True),
    ("Handover to operations", 1.00, "Handover", True),
]
MILESTONES_DIG = [
    ("Project charter approved", 0.05, "Initiation", True),
    ("Requirements signed off", 0.18, "Planning", True),
    ("Solution design approved", 0.35, "Design", True),
    ("Pilot site live", 0.60, "Implementation", False),
    ("Rollout completed", 0.82, "Implementation", True),
    ("Validation and adoption review", 0.93, "Validation", True),
    ("Handover to line organisation", 1.00, "Handover", True),
]

RISK_LIBRARY = {
    "Supplier": [("Key equipment delivery delayed by supplier", "Supplier capacity constraints and long lead times", "Installation slips and production plan is affected")],
    "Schedule": [("Installation window conflicts with production peak", "Limited shutdown windows during high season", "Installation must be split into several short windows"),
                 ("Design approval takes longer than planned", "Many stakeholders involved in design reviews", "Procurement starts late")],
    "Technical": [("Interface with existing control systems more complex than expected", "Legacy PLC interfaces are poorly documented", "Additional engineering effort and commissioning time"),
                  ("New equipment does not reach design capacity", "Unproven configuration in this layout", "Throughput target not met at handover")],
    "Financial": [("Equipment prices increase before order", "Raw material and component price inflation", "Budget overrun"),
                  ("Currency exposure on imported equipment", "Equipment priced in a different currency", "Forecast at completion increases")],
    "Resource": [("Key engineer unavailable during commissioning", "Shared resources across several projects", "Commissioning delayed")],
    "Safety": [("Unsafe interaction between people and new automated equipment", "Mixed traffic of people, forklifts and robots", "Safety incident and stop of operation")],
    "Quality": [("Increased scrap during ramp-up", "New process parameters not yet stable", "Higher material cost and rework")],
    "Operational": [("Production disruption during cut-over", "Old and new systems must run in parallel", "Lost output during transition")],
    "Regulatory": [("Machine safety documentation incomplete at handover", "Documentation responsibilities unclear", "Handover cannot be signed off")],
    "Environmental": [("Energy consumption higher than assumed", "Assumptions based on supplier data only", "Sustainability targets not met")],
}

ISSUE_LIBRARY = [
    ("Supplier confirmed late delivery of conveyor modules", "Supplier production backlog", "High"),
    ("FAT revealed sensor alignment problem", "Mounting tolerance outside specification", "Medium"),
    ("Commissioning engineer on sick leave", "Unplanned absence", "Medium"),
    ("Budget forecast not updated by cost owner", "Missing reporting discipline", "Low"),
    ("Drawings out of date after layout change", "Change not reflected in document control", "Medium"),
    ("Cut-over test caused 4 h production stop", "Incomplete cut-over procedure", "High"),
    ("Test data from pilot site incomplete", "Data collection not configured on all machines", "Low"),
    ("Packaging line output below design speed", "Carton feeding unstable", "Critical"),
    ("Permit for building work delayed", "Authority processing time", "Medium"),
]

CR_TYPES = ["Scope Change", "Budget Change", "Schedule Change", "Technical Change", "Resource Change", "Requirement Change"]

SUPPLIERS = ["Kestrel Conveyor Systems", "Orvik Moulding Machinery", "Brannholt Automation", "Lumen Robotics",
             "Talvik Packaging Solutions", "Seravo Vision Systems", "Halden Storage Technology"]

# Equipment per site: (type, count)
EQUIPMENT_PLAN = {
    "NMC": {"Injection Moulding Machine": 24, "Conveyor System": 4, "Sorting System": 1, "Automated Storage and Retrieval System": 1, "AGV System": 1, "Packaging Line": 3, "Quality Inspection System": 2, "Material Buffer": 2, "Central Material Distribution System": 1},
    "CEM": {"Injection Moulding Machine": 56, "Conveyor System": 5, "Sorting System": 2, "AGV System": 1, "Packaging Line": 4, "Quality Inspection System": 2, "Material Buffer": 3, "Central Material Distribution System": 1},
    "NAM": {"Injection Moulding Machine": 28, "Conveyor System": 4, "Sorting System": 1, "Automated Storage and Retrieval System": 1, "Packaging Line": 3, "Quality Inspection System": 2, "Material Buffer": 2, "Central Material Distribution System": 1},
    "APM": {"Injection Moulding Machine": 30, "Conveyor System": 4, "Sorting System": 1, "AMR System": 1, "Packaging Line": 3, "Quality Inspection System": 1, "Material Buffer": 2, "Central Material Distribution System": 1},
    "WEM": {"Injection Moulding Machine": 20, "Conveyor System": 3, "Sorting System": 1, "AMR System": 1, "Industrial Robot": 4, "Packaging Line": 2, "Quality Inspection System": 1, "Material Buffer": 2, "Central Material Distribution System": 1},
    "GEI": {"Injection Moulding Machine": 4, "Conveyor System": 1, "Industrial Robot": 2, "Quality Inspection System": 1},
}

EQUIPMENT_PREFIX = {
    "Injection Moulding Machine": "IMM", "Conveyor System": "CNV", "Sorting System": "SRT",
    "Automated Storage and Retrieval System": "ASRS", "AGV System": "AGV", "AMR System": "AMR",
    "Industrial Robot": "ROB", "Packaging Line": "PKG", "Quality Inspection System": "QIS",
    "Material Buffer": "BUF", "Central Material Distribution System": "CMD",
}

# Flagship case (PRJ-001) — Moulding Hall 2 at CEM. Units: boxes per hour; 1 box = 800 elements.
CASE = {
    "siteId": "CEM",
    "area": "Moulding Hall 2",
    "boxSize": 800,
    "moulding": {"machinesAsIs": 32, "machinesAfterExpansion": 44, "cavities": 8, "cycleTimeS": 12.0,
                 "availability": 0.92, "scrapRate": 0.015},
    "stages": [
        {"key": "conveyor", "name": "Conveyor transport", "designCapacity": 110, "availability": 0.95, "toBeDesignCapacity": 160, "toBeAvailability": 0.97},
        {"key": "sorting", "name": "Sorting", "designCapacity": 150, "availability": 0.94},
        {"key": "packaging", "name": "Buffer storage & packaging", "designCapacity": 160, "availability": 0.96},
    ],
    "bufferCapacityBoxes": 120,
    "businessCase": {
        "investment": 1_850_000, "operatingHours": 6000, "contributionPerBox": 7.5,
        "otherSavings": 0, "extraOpex": 60_000, "lifetimeYears": 10, "discountRate": 0.08,
        "scenarios": {
            "Conservative": {"operatingHours": 5000, "contributionPerBox": 5.5, "extraOpex": 75_000},
            "Expected": {},
            "Optimistic": {"operatingHours": 6800, "contributionPerBox": 9.0, "extraOpex": 50_000},
        },
    },
    "alternatives": [
        {"name": "Do nothing", "capex": 0, "annualCost": 0, "note": "Moulding machines are blocked when the buffer is full; the recovered output is lost."},
        {"name": "Interim manual transport", "capex": 40_000, "annualCost": 310_000, "note": "Forklift shuttle with two operators per shift. Adds traffic and safety exposure in the hall."},
        {"name": "Conveyor upgrade (recommended)", "capex": 1_850_000, "annualCost": 60_000, "note": "New conveyor loop with 160 boxes/h design capacity. Removes the bottleneck with headroom."},
    ],
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def d(s: str) -> date:
    return date.fromisoformat(s)


def iso(x: date | None) -> str | None:
    return x.isoformat() if x else None


def s_curve(x: float) -> float:
    """Cumulative spend share for progress share x (logistic, normalised to 0..1)."""
    x = min(max(x, 0.0), 1.0)
    k = 8.0
    lo, hi = 1 / (1 + math.exp(k * 0.5)), 1 / (1 + math.exp(-k * 0.5))
    return (1 / (1 + math.exp(-k * (x - 0.5))) - lo) / (hi - lo)


def month_starts(start: date, end: date) -> list[date]:
    out, cur = [], date(start.year, start.month, 1)
    while cur <= end:
        out.append(cur)
        cur = date(cur.year + (cur.month // 12), cur.month % 12 + 1, 1)
    return out


def phase_index(phase: str) -> int:
    return LIFECYCLE.index(phase)


# ---------------------------------------------------------------------------
# Generator
# ---------------------------------------------------------------------------

def build(seed: int) -> dict:
    rng = random.Random(seed)

    sites = [{"id": sid, "name": name, "region": region, "country": country, "capabilities": caps,
              "operationalStatus": "Operational"} for sid, name, region, country, caps in SITES]

    # People --------------------------------------------------------------
    people, used = [], set()
    pid = 1
    for role, dept, count in ROLES:
        for i in range(count):
            while True:
                fn, ln = rng.choice(FIRST), rng.choice(LAST)
                if (fn, ln) not in used:
                    used.add((fn, ln))
                    break
            if role == "Factory Director":
                site = SITES[i % len(SITES)][0]
            elif role in ("Portfolio Manager", "Digital Solutions Architect"):
                site = "GEI"
            else:
                site = rng.choice([s[0] for s in SITES[:5]])
            people.append({
                "id": f"EMP-{pid:03d}", "name": f"{fn} {ln}", "role": role, "department": dept, "siteId": site,
                "email": f"{fn.lower()}.{ln.lower().replace('ó', 'o').replace('ł', 'l')}@brickworks.example",
            })
            pid += 1
    by_role = lambda r: [p for p in people if p["role"] == r]  # noqa: E731
    pms, directors = by_role("Project Manager"), {p["siteId"]: p for p in by_role("Factory Director")}

    # Projects, milestones, costs ----------------------------------------
    projects, milestones, costs = [], [], []
    ms_id = 1
    tx_id = 1
    cost_categories = ["Equipment", "Installation", "Engineering", "Internal labour", "Software", "Training"]
    for idx, (pid_, name, site, cat, prio, start_s, end_s, budget, factor, delay, special, tmpl, strategic, desc) in enumerate(PROJECTS):
        start, end = d(start_s), d(end_s)
        pm = pms[idx % len(pms)]
        if pid_ == "PRJ-001":
            pm = pms[0]
        sponsor = directors.get(site, directors["GEI"])
        template = MILESTONES_ENG if tmpl == "eng" else MILESTONES_DIG
        dur = (end - start).days
        cutoff = AS_OF
        if special == "Cancelled":
            cutoff = d("2026-04-17")
        elif special == "On Hold":
            cutoff = d("2026-08-14")

        p_ms = []
        for seq, (mname, frac, completes, gate) in enumerate(template, start=1):
            planned = start + timedelta(days=round(dur * frac))
            slip = delay if frac > 0.3 else max(0, delay // 4)
            jitter = rng.randint(-3, 4) if delay > 0 else rng.randint(-4, 0)
            candidate = planned + timedelta(days=slip + jitter)
            actual = candidate if candidate <= cutoff else None
            if special == "Closed":
                actual = planned + timedelta(days=delay + jitter)
            p_ms.append({
                "id": f"MS-{ms_id:04d}", "projectId": pid_, "seq": seq, "name": mname, "completesPhase": completes,
                "isGate": gate, "plannedDate": planned, "actualDate": actual,
            })
            ms_id += 1

        # lifecycle phase derives from milestones
        if special in ("Closed", "On Hold", "Cancelled"):
            phase = special
        else:
            nxt = next((m for m in p_ms if m["actualDate"] is None), None)
            phase = "Handover" if nxt is None else (
                "Initiation" if nxt["completesPhase"] == "Initiation" else nxt["completesPhase"])
        # progress: plan fraction of last completed milestone + partial credit in the current segment
        fracs = [f for (_, f, _, _) in template]
        done = [i for i, m in enumerate(p_ms) if m["actualDate"]]
        last = done[-1] if done else -1
        prev_frac = fracs[last] if last >= 0 else 0.0
        if last + 1 < len(fracs) and special not in ("Closed",):
            seg_start = p_ms[last]["actualDate"] if last >= 0 else start
            seg_end = p_ms[last + 1]["plannedDate"]
            span = max((seg_end - seg_start).days, 1)
            part = min(max((cutoff - seg_start).days / span, 0), 0.8)
            progress = prev_frac + (fracs[last + 1] - prev_frac) * part
        else:
            progress = 1.0 if special == "Closed" else prev_frac
        progress = round(progress, 3)

        fac = budget * factor
        if special == "Closed":
            actual_cost = fac
        else:
            actual_cost = fac * s_curve(progress) if progress > 0 else 0.0
        if special == "Cancelled":
            fac = actual_cost
        actual_cost = round(actual_cost, -2)
        fac = round(fac, -2)

        # monthly cost transactions following the S-curve between start and cutoff/actual end
        last_date = p_ms[-1]["actualDate"] if special == "Closed" else min(cutoff, AS_OF)
        months = month_starts(start, last_date) if actual_cost > 0 else []
        if months:
            weights = []
            for i, _ in enumerate(months):
                a, b = i / len(months), (i + 1) / len(months)
                weights.append(max(s_curve(b) - s_curve(a), 0.001))
            total_w = sum(weights)
            remaining = actual_cost
            for i, m in enumerate(months):
                amount = round(actual_cost * weights[i] / total_w, -1) if i < len(months) - 1 else round(remaining, -1)
                remaining -= amount
                if amount <= 0:
                    continue
                # split into 1-2 categories
                cats = rng.sample(cost_categories[:4] if tmpl == "eng" else ["Software", "Internal labour", "Engineering", "Training"], 2)
                share = rng.uniform(0.55, 0.85)
                for c, amt in ((cats[0], round(amount * share, -1)), (cats[1], amount - round(amount * share, -1))):
                    if amt == 0:
                        continue
                    day = min(m + timedelta(days=rng.randint(5, 25)), last_date)
                    costs.append({"id": f"TX-{tx_id:05d}", "projectId": pid_, "date": iso(day), "category": c,
                                  "amount": round(amt, 2)})
                    tx_id += 1
            actual_cost = round(sum(t["amount"] for t in costs if t["projectId"] == pid_), 2)
            if special in ("Closed", "Cancelled"):
                fac = actual_cost

        actual_end = p_ms[-1]["actualDate"] if special == "Closed" else (cutoff if special == "Cancelled" else None)
        projects.append({
            "id": pid_, "name": name, "siteId": site, "category": cat, "priority": prio, "strategic": strategic,
            "description": desc, "projectManagerId": pm["id"], "sponsorId": sponsor["id"],
            "startDate": start_s, "plannedEndDate": end_s, "actualEndDate": iso(actual_end),
            "phase": phase, "progress": progress, "budget": float(budget), "actualCost": actual_cost,
            "forecastAtCompletion": fac, "template": tmpl,
        })
        for m in p_ms:
            milestones.append(m)

    # Risks -------------------------------------------------------------
    risks, rid = [], 1
    fixed_risks = {
        "PRJ-001": [("Supplier", 0, 4, 5, "Open"), ("Schedule", 0, 3, 4, "Open"), ("Technical", 0, 3, 3, "Mitigating"),
                    ("Operational", 0, 2, 4, "Mitigating"), ("Safety", 0, 2, 5, "Mitigating"), ("Financial", 1, 2, 3, "Closed")],
        "PRJ-006": [("Supplier", 0, 4, 5, "Open"), ("Technical", 1, 4, 4, "Open"), ("Financial", 0, 4, 4, "Open")],
        "PRJ-014": [("Financial", 0, 4, 5, "Open"), ("Resource", 0, 3, 4, "Open")],
        "PRJ-003": [("Technical", 0, 3, 5, "Open"), ("Schedule", 1, 3, 3, "Open")],
    }
    for p in projects:
        if p["phase"] in ("Cancelled",):
            continue
        spec = fixed_risks.get(p["id"])
        if spec is None:
            n = rng.randint(2, 5) if p["phase"] != "Closed" else 2
            spec = []
            for _ in range(n):
                cat = rng.choice(list(RISK_LIBRARY))
                li = rng.choice([1, 2, 2, 3, 3, 3, 4])
                im = rng.choice([2, 3, 3, 4, 4, 5])
                if li * im >= 20:
                    li = 3
                status = "Closed" if p["phase"] == "Closed" else rng.choice(["Open", "Open", "Mitigating", "Closed"])
                spec.append((cat, rng.randrange(len(RISK_LIBRARY[cat])), li, im, status))
        start = d(p["startDate"])
        for cat, lib_i, li, im, status in spec:
            title, cause, consequence = RISK_LIBRARY[cat][lib_i % len(RISK_LIBRARY[cat])]
            identified = start + timedelta(days=rng.randint(10, max(11, min(200, (AS_OF - start).days - 20) if AS_OF > start else 11)))
            identified = min(identified, AS_OF - timedelta(days=7))
            score = risk_score(li, im)
            rli, rim = max(1, li - rng.randint(1, 2)), max(1, im - rng.randint(0, 1))
            closed_on = None
            if status == "Closed":
                closed_on = min(identified + timedelta(days=rng.randint(30, 120)), AS_OF - timedelta(days=1))
            owner = rng.choice([x for x in people if x["role"] in ("Project Manager", "Material Handling Engineer", "Moulding Engineer", "Procurement Specialist", "Financial Controller", "Quality Engineer")])
            if p["id"] == "PRJ-001" and cat == "Supplier":
                title = "Conveyor module delivery delayed by supplier"
                cause = "Supplier (Kestrel Conveyor Systems) reports a production backlog on drive modules"
                consequence = "Installation in Moulding Hall 2 slips by 3-4 weeks; moulding stays blocked longer"
                owner = by_role("Procurement Specialist")[0]
                identified = d("2026-11-13")
            risks.append({
                "id": f"RSK-{rid:03d}", "projectId": p["id"], "title": title, "category": cat, "cause": cause,
                "consequence": consequence, "likelihood": li, "impact": im, "score": score, "rating": risk_rating(score),
                "residualLikelihood": rli, "residualImpact": rim, "residualScore": rli * rim,
                "residualRating": risk_rating(rli * rim), "ownerId": owner["id"], "status": status,
                "identifiedDate": iso(identified), "closedDate": iso(closed_on),
                "reviewDate": iso(AS_OF + timedelta(days=rng.choice([7, 14, 21, 28]))) if status != "Closed" else None,
                "mitigation": {
                    "Supplier": "Weekly expediting calls, dual-source critical components, agree penalty clause",
                    "Schedule": "Split installation into weekend windows, align with production planning early",
                    "Technical": "Early interface workshop with controls team, simulate signals before FAT",
                    "Financial": "Lock prices at order, hold contingency, monthly forecast review",
                    "Resource": "Name a backup engineer, plan commissioning with resource manager",
                    "Safety": "Risk assessment per EN ISO 12100, segregated traffic zones, safety walk before start-up",
                    "Quality": "Ramp-up plan with extra inspection, parameter windows approved by quality",
                    "Operational": "Run old and new systems in parallel, rehearse cut-over, keep buffer full",
                    "Regulatory": "Documentation checklist owned by the project assistant, review at validation gate",
                    "Environmental": "Measure energy during FAT, update the business case with measured values",
                }[cat],
            })
            rid += 1

    # Issues ------------------------------------------------------------
    issues, iid = [], 1
    issue_projects = ["PRJ-001", "PRJ-001", "PRJ-006", "PRJ-006", "PRJ-006", "PRJ-002", "PRJ-010", "PRJ-011", "PRJ-014",
                      "PRJ-012", "PRJ-022", "PRJ-005", "PRJ-008", "PRJ-015", "PRJ-003", "PRJ-016", "PRJ-021"]
    for n, prj in enumerate(issue_projects):
        p = next(x for x in projects if x["id"] == prj)
        if prj == "PRJ-001" and n == 0:
            title, root, sev = ISSUE_LIBRARY[0]
            raised = d("2026-11-27")
        elif prj == "PRJ-001":
            title, root, sev = ISSUE_LIBRARY[4]
            raised = d("2026-10-08")
        elif prj == "PRJ-006" and n == 2:
            title, root, sev = ISSUE_LIBRARY[7]
            raised = d("2026-10-30")
        else:
            title, root, sev = ISSUE_LIBRARY[rng.choice([1, 2, 3, 4, 5, 6, 8])]
            lo = d(p["startDate"]) + timedelta(days=30)
            hi = (d(p["actualEndDate"]) if p["actualEndDate"] else AS_OF) - timedelta(days=5)
            raised = lo + timedelta(days=rng.randint(0, max(0, (hi - lo).days)))
        closed = p["phase"] in ("Closed",)
        if closed or (raised < AS_OF - timedelta(days=60) and rng.random() < 0.6):
            status = "Resolved"
            resolved = raised + timedelta(days=rng.randint(5, 40))
            if p["actualEndDate"]:
                resolved = min(resolved, d(p["actualEndDate"]))
            resolved = min(resolved, AS_OF)
        else:
            status = rng.choice(["Open", "In Progress"]) if not (prj == "PRJ-001" and n == 0) else "Open"
            resolved = None
        issues.append({
            "id": f"ISS-{iid:03d}", "projectId": prj, "title": title, "rootCause": root, "severity": sev,
            "status": status, "raisedDate": iso(raised), "targetDate": iso(raised + timedelta(days=21)),
            "resolvedDate": iso(resolved),
            "ownerId": next(x for x in projects if x["id"] == prj)["projectManagerId"],
        })
        iid += 1

    # Change requests -----------------------------------------------------
    crs = []
    cr_specs = [
        ("PRJ-001", "Schedule Change", "Extend installation window by 3 weeks due to late conveyor modules", "Under Review", 65_000, 21, "2026-12-03"),
        ("PRJ-001", "Technical Change", "Add accumulation zone before sorting infeed", "Approved", 48_000, 0, "2026-06-15"),
        ("PRJ-002", "Scope Change", "Add 4 machines to phase 2 of the expansion", "Rejected", 1_900_000, 60, "2026-04-20"),
        ("PRJ-002", "Schedule Change", "Move commissioning of machines 41-44 to January", "Approved", 0, 28, "2026-09-07"),
        ("PRJ-006", "Budget Change", "Additional budget for carton feeder redesign", "Submitted", 240_000, 35, "2026-12-07"),
        ("PRJ-006", "Technical Change", "Replace carton magazine with servo-driven feeder", "Approved", 120_000, 14, "2026-08-24"),
        ("PRJ-003", "Requirement Change", "Include returnable box handling in ASRS scope", "Under Review", 310_000, 30, "2026-11-23"),
        ("PRJ-010", "Scope Change", "Extend predictive models to conveyor drives", "Approved", 60_000, 21, "2026-07-13"),
        ("PRJ-011", "Schedule Change", "Two-week extension for camera recalibration", "Implemented", 15_000, 14, "2026-10-05"),
        ("PRJ-014", "Budget Change", "Price increase on moulding machines", "Under Review", 290_000, 0, "2026-11-30"),
        ("PRJ-012", "Resource Change", "Add one data engineer for 4 months", "Approved", 72_000, 0, "2026-05-25"),
        ("PRJ-021", "Scope Change", "Include monthly report template in standard", "Approved", 12_000, 10, "2026-08-10"),
        ("PRJ-022", "Requirement Change", "Add confidentiality metadata to all libraries", "Returned for Revision", 8_000, 7, "2026-11-16"),
        ("PRJ-005", "Scope Change", "Add compressed air leak detection", "Implemented", 35_000, 0, "2026-04-06"),
        ("PRJ-016", "Scope Change", "Extend standard work to regrind handling", "Draft", 6_000, 0, None),
        ("PRJ-004", "Requirement Change", "Pilot AMR fleet size from 4 to 6 units", "Withdrawn", 95_000, 0, "2026-10-12"),
    ]
    approvers = by_role("Portfolio Manager") + by_role("Financial Controller")
    for n, (prj, typ, title, status, cost, days, submitted) in enumerate(cr_specs, start=1):
        sub = d(submitted) if submitted else None
        decided = None
        if status in ("Approved", "Rejected", "Implemented", "Returned for Revision"):
            decided = sub + timedelta(days=rng.randint(4, 19))
            decided = min(decided, AS_OF)
        p = next(x for x in projects if x["id"] == prj)
        crs.append({
            "id": f"CR-{n:03d}", "projectId": prj, "type": typ, "title": title, "status": status,
            "costImpact": float(cost), "scheduleImpactDays": days, "submittedDate": iso(sub), "decisionDate": iso(decided),
            "requestedById": p["projectManagerId"],
            "approverId": approvers[n % len(approvers)]["id"] if decided else None,
            "approvalLeadTimeDays": (decided - sub).days if decided and sub else None,
        })

    # Decisions ----------------------------------------------------------
    decisions = [
        {"id": "DEC-001", "projectId": "PRJ-001", "date": "2026-03-20", "title": "Select conveyor upgrade over interim manual transport",
         "decision": "Proceed with a new conveyor loop (160 boxes/h design capacity).",
         "rationale": "Removes the transport bottleneck with headroom; manual transport adds recurring cost and forklift traffic in the hall.",
         "decisionMakerId": directors["CEM"]["id"]},
        {"id": "DEC-002", "projectId": "PRJ-001", "date": "2026-06-18", "title": "Add accumulation zone before sorting infeed",
         "decision": "Approve CR-002 and include a 20-box accumulation zone.", "rationale": "Protects sorting from surges after machine changeovers.",
         "decisionMakerId": by_role("Portfolio Manager")[0]["id"]},
        {"id": "DEC-003", "projectId": "PRJ-002", "date": "2026-04-30", "title": "Reject phase-2 scope extension",
         "decision": "Keep expansion at 12 machines.", "rationale": "Downstream transport and sorting capacity cannot absorb more volume before PRJ-001 is completed.",
         "decisionMakerId": by_role("Portfolio Manager")[0]["id"]},
        {"id": "DEC-004", "projectId": "PRJ-021", "date": "2026-06-05", "title": "One weekly report template for all sites",
         "decision": "Adopt the BrickOps weekly status template and KPI dictionary as the standard.", "rationale": "Comparable portfolio reporting and less manual consolidation.",
         "decisionMakerId": by_role("Portfolio Manager")[1]["id"]},
        {"id": "DEC-005", "projectId": "PRJ-019", "date": "2026-04-17", "title": "Cancel production line relocation",
         "decision": "Cancel PRJ-019 and release remaining budget.", "rationale": "Site layout strategy changed; relocation no longer needed.",
         "decisionMakerId": directors["WEM"]["id"]},
    ]

    # Actions --------------------------------------------------------------
    actions, aid = [], 1
    action_texts = ["Update cost forecast in the weekly report", "Confirm delivery date with supplier", "Book shutdown window with production planning",
                    "Prepare stage gate evidence pack", "Review FAT protocol with quality", "Update risk register after workshop",
                    "Send meeting minutes to stakeholders", "Upload signed acceptance report to the project library",
                    "Align KPI definitions with finance", "Prepare steering committee slides"]
    sources = ["Meeting", "Risk", "Issue", "Stage gate", "Change request", "Meeting"]
    support_people = by_role("Project Assistant") + pms
    for p in projects:
        if p["phase"] in ("Closed", "Cancelled"):
            continue
        for _ in range(rng.randint(1, 4)):
            due = AS_OF + timedelta(days=rng.randint(-20, 25))
            done = due < AS_OF and rng.random() < 0.55
            actions.append({
                "id": f"ACT-{aid:03d}", "projectId": p["id"], "title": rng.choice(action_texts), "source": rng.choice(sources),
                "ownerId": rng.choice(support_people)["id"], "dueDate": iso(due),
                "status": "Done" if done else "Open", "completedDate": iso(due - timedelta(days=rng.randint(0, 3))) if done else None,
            })
            aid += 1
    # flagship-specific actions
    for title, due, status, owner in [
        ("Confirm new delivery date for conveyor drive modules", "2026-12-15", "Open", by_role("Procurement Specialist")[0]["id"]),
        ("Re-plan installation windows with production planning", "2026-12-18", "Open", pms[0]["id"]),
        ("Prepare steering committee decision on CR-001", "2026-12-14", "Open", by_role("Project Assistant")[0]["id"]),
        ("Update business case with revised schedule", "2026-12-09", "Open", by_role("Financial Controller")[0]["id"]),
    ]:
        actions.append({"id": f"ACT-{aid:03d}", "projectId": "PRJ-001", "title": title, "source": "Meeting", "ownerId": owner,
                        "dueDate": due, "status": status, "completedDate": None})
        aid += 1

    # Equipment & metrics ----------------------------------------------------
    equipment, metrics = [], []
    months = month_starts(date(2025, 12, 1), date(2026, 11, 1))
    eq_counter = {}
    for site, plan in EQUIPMENT_PLAN.items():
        for etype, count in plan.items():
            for n in range(count):
                eq_counter[(site, etype)] = eq_counter.get((site, etype), 0) + 1
                code = f"{site}-{EQUIPMENT_PREFIX[etype]}-{eq_counter[(site, etype)]:02d}"
                area = "Moulding Hall 2" if site == "CEM" and etype == "Injection Moulding Machine" and n >= 12 else (
                    "Moulding Hall 1" if etype == "Injection Moulding Machine" else {
                        "Conveyor System": "Material transport", "Sorting System": "Sorting", "Material Buffer": "Buffer storage",
                        "Packaging Line": "Packaging", "Quality Inspection System": "Quality", "Automated Storage and Retrieval System": "Warehouse",
                        "AGV System": "Material transport", "AMR System": "Material transport", "Industrial Robot": "Packaging",
                        "Central Material Distribution System": "Raw material"}[etype])
                rec = {"id": code, "siteId": site, "type": etype, "area": area, "status": "Operational",
                       "manufacturer": rng.choice(SUPPLIERS), "installedDate": iso(date(rng.randint(2012, 2024), rng.randint(1, 12), 1))}
                if etype == "Injection Moulding Machine":
                    cav = rng.choice([4, 8, 8, 8, 16])
                    cyc = round(rng.uniform(9, 16), 1)
                    rec.update({"clampForceT": rng.choice([80, 110, 150, 200]), "cavities": cav, "cycleTimeS": cyc,
                                "designCapacityPerHour": round(cav * 3600 / cyc), "capacityUnit": "elements/h"})
                    if site == "CEM" and area == "Moulding Hall 2":
                        rec.update({"cavities": 8, "cycleTimeS": 12.0, "designCapacityPerHour": 2400})
                        hall2_index = n - 12  # 0..31 existing, 32..43 new
                        if hall2_index >= 32:
                            # PRJ-002 machines: commissioned in batches from June 2026, last 4 still being installed
                            rec["status"] = "Under Installation" if hall2_index >= 40 else "Operational"
                            rec["installedDate"] = ["2026-06-01", "2026-08-01", "2026-10-01", None][(hall2_index - 32) // 4 if hall2_index < 44 else 3] if hall2_index < 40 else None
                            rec["relatedProjectId"] = "PRJ-002"
                elif etype in ("Conveyor System", "Sorting System", "Packaging Line", "Material Buffer", "AGV System", "AMR System",
                               "Automated Storage and Retrieval System", "Central Material Distribution System"):
                    cap = {"Conveyor System": rng.choice([100, 120, 140]), "Sorting System": rng.choice([130, 150]),
                           "Packaging Line": rng.choice([60, 70, 80]), "Material Buffer": rng.choice([80, 120, 160]),
                           "AGV System": 40, "AMR System": 35, "Automated Storage and Retrieval System": 200,
                           "Central Material Distribution System": 12}[etype]
                    unit = {"Material Buffer": "boxes (capacity)", "Central Material Distribution System": "t/h"}.get(etype, "boxes/h")
                    rec.update({"designCapacityPerHour": cap, "capacityUnit": unit})
                    if code == "CEM-CNV-02":
                        rec.update({"designCapacityPerHour": 110, "area": "Moulding Hall 2 to sorting", "relatedProjectId": "PRJ-001",
                                    "installedDate": "2014-05-01"})
                    if code == "CEM-SRT-02":
                        rec.update({"designCapacityPerHour": 150, "area": "Sorting (Hall 2)"})
                    if code == "CEM-BUF-02":
                        rec.update({"designCapacityPerHour": 120, "area": "Hall 2 outbound buffer"})
                else:
                    rec.update({"designCapacityPerHour": None, "capacityUnit": None})
                if site == "NAM" and etype == "Packaging Line" and n == 0:
                    rec["status"] = "Unplanned Downtime"
                if site == "WEM" and etype == "Conveyor System" and n == 2:
                    rec["status"] = "Planned Maintenance"
                equipment.append(rec)

    # monthly metrics for every equipment with a throughput capacity
    hall2 = [e for e in equipment if e["siteId"] == "CEM" and e.get("area") == "Moulding Hall 2"]
    conveyor = next(e for e in equipment if e["id"] == "CEM-CNV-02")
    flow_case = CASE
    box = flow_case["boxSize"]
    for m in months:
        days_in_month = (date(m.year + (m.month // 12), m.month % 12 + 1, 1) - m).days
        planned_hours = days_in_month * 24 * 0.8  # 80% of calendar time planned for production
        # how many hall-2 machines are running this month
        running_hall2 = [e for e in hall2 if e["status"] == "Operational" and (e["installedDate"] is None or d(e["installedDate"]) <= m)]
        hall2_rate_boxes = sum(e["designCapacityPerHour"] * 0.92 * (1 - 0.015) for e in running_hall2) / box
        conv_eff = conveyor["designCapacityPerHour"] * 0.95
        blocked_share = max(0.0, 1 - conv_eff / hall2_rate_boxes) if hall2_rate_boxes > 0 else 0.0
        for e in equipment:
            if e["designCapacityPerHour"] is None or e["capacityUnit"] == "boxes (capacity)" or e["capacityUnit"] == "t/h":
                continue
            if e["installedDate"] and d(e["installedDate"]) > m:
                continue
            if e["status"] == "Under Installation":
                continue
            avail = rng.uniform(0.86, 0.96)
            if e["status"] == "Unplanned Downtime" and m >= date(2026, 10, 1):
                avail = rng.uniform(0.55, 0.7)
            unplanned = planned_hours * (1 - avail) * rng.uniform(0.35, 0.65)
            planned_maint = planned_hours * (1 - avail) - unplanned
            run_hours = planned_hours * avail
            blocked = 0.0
            if e in running_hall2:
                avail = 0.92
                run_hours = planned_hours * avail
                planned_maint = planned_hours * 0.05
                unplanned = planned_hours * 0.03
                blocked = run_hours * blocked_share
            productive = run_hours - blocked
            perf = rng.uniform(0.9, 0.98) if e not in running_hall2 else 1.0
            output = e["designCapacityPerHour"] * productive * perf
            reject_rate = rng.uniform(0.005, 0.025) if e["type"] in ("Injection Moulding Machine", "Packaging Line") else 0.0
            if e in running_hall2:
                reject_rate = 0.015
            if e["id"] == conveyor["id"]:
                output = min(hall2_rate_boxes, conv_eff) * planned_hours
                run_hours = planned_hours * 0.95
            metrics.append({
                "equipmentId": e["id"], "month": iso(m), "plannedHours": round(planned_hours, 1), "runHours": round(run_hours, 1),
                "plannedDowntimeHours": round(planned_maint, 1), "unplannedDowntimeHours": round(unplanned, 1),
                "blockedHours": round(blocked, 1), "output": round(output), "rejects": round(output * reject_rate),
                "unit": "elements" if e["capacityUnit"] == "elements/h" else "boxes",
                "designOutput": round(e["designCapacityPerHour"] * planned_hours),
            })

    # Case study results ----------------------------------------------------
    mo = CASE["moulding"]
    def flow(machines: int, to_be: bool):
        elements = moulding_elements_per_hour(machines, mo["cavities"], mo["cycleTimeS"], mo["availability"], mo["scrapRate"])
        stages = [Stage(s["key"], s["name"], s.get("toBeDesignCapacity", s["designCapacity"]) if to_be else s["designCapacity"],
                        s.get("toBeAvailability", s["availability"]) if to_be else s["availability"]) for s in CASE["stages"]]
        r = material_flow(elements / CASE["boxSize"], stages, CASE["bufferCapacityBoxes"])
        return {"elementsPerHour": elements, "inputRate": r.input_rate, "throughput": r.throughput, "bottleneck": r.bottleneck,
                "shortfall": r.shortfall, "bufferFillHours": r.buffer_fill_hours, "utilisation": r.utilisation}
    before = flow(mo["machinesAsIs"], False)
    as_is = flow(mo["machinesAfterExpansion"], False)
    to_be = flow(mo["machinesAfterExpansion"], True)
    bc = CASE["businessCase"]
    scenarios = {}
    for name, override in bc["scenarios"].items():
        params = {**{k: v for k, v in bc.items() if k != "scenarios"}, **override}
        r = business_case(BusinessCaseInput(params["investment"], to_be["throughput"] - as_is["throughput"], params["operatingHours"],
                                            params["contributionPerBox"], params["otherSavings"], params["extraOpex"],
                                            params["lifetimeYears"], params["discountRate"]))
        scenarios[name] = {"inputs": params, "extraBoxesPerYear": r.extra_boxes_per_year, "extraContribution": r.extra_contribution,
                           "netAnnualBenefit": r.net_annual_benefit, "paybackYears": r.payback_years, "roi": r.roi, "npv": r.npv}
    case_results = {"beforeExpansion": before, "asIs": as_is, "toBe": to_be, "businessCase": scenarios,
                    "improvementPct": to_be["throughput"] / as_is["throughput"] - 1}

    # Weekly snapshots for trend reporting (12 weeks) -------------------------
    snapshots = []
    for w in range(11, -1, -1):
        snap_date = AS_OF - timedelta(weeks=w)
        for p in projects:
            # Cancelled and closed projects stay in the snapshot so that portfolio spend reconciles with FactCost
            if d(p["startDate"]) > snap_date:
                continue
            spent = sum(t["amount"] for t in costs if t["projectId"] == p["id"] and d(t["date"]) <= snap_date)
            pms_ = [m for m in milestones if m["projectId"] == p["id"]]
            done_n = sum(1 for m in pms_ if m["actualDate"] and m["actualDate"] <= snap_date)
            overdue_n = sum(1 for m in pms_ if m["plannedDate"] < snap_date and not (m["actualDate"] and m["actualDate"] <= snap_date))
            open_risks = [r for r in risks if r["projectId"] == p["id"] and d(r["identifiedDate"]) <= snap_date and not (r["closedDate"] and d(r["closedDate"]) <= snap_date)]
            snapshots.append({
                "week": f"{snap_date.isocalendar().year}-W{snap_date.isocalendar().week:02d}", "date": iso(snap_date), "projectId": p["id"],
                "actualCost": round(spent, 2), "milestonesCompleted": done_n, "milestonesOverdue": overdue_n if p["phase"] not in ("Closed", "Cancelled", "On Hold") else 0,
                "openRisks": len(open_risks), "openCriticalRisks": sum(1 for r in open_risks if r["rating"] == "Critical"),
            })

    # Serialise milestones (dates -> iso, derived status)
    ms_out = []
    for m in milestones:
        p = next(x for x in projects if x["id"] == m["projectId"])
        if m["actualDate"]:
            status = "Completed"
        elif p["phase"] == "Cancelled":
            status = "Cancelled"
        elif m["plannedDate"] < AS_OF and p["phase"] != "On Hold":
            status = "Overdue"
        else:
            status = "Upcoming"
        ms_out.append({**m, "plannedDate": iso(m["plannedDate"]), "actualDate": iso(m["actualDate"]), "status": status,
                       "daysLate": ((m["actualDate"] or AS_OF) - m["plannedDate"]).days if status in ("Completed", "Overdue") else None})

    # Health (transparent rules — see docs/KPI_DICTIONARY.md) -----------------
    for p in projects:
        p_ms = [m for m in ms_out if m["projectId"] == p["id"]]
        overdue = [m for m in p_ms if m["status"] == "Overdue"]
        max_late = max([m["daysLate"] for m in overdue], default=0)
        variance_pct = (p["budget"] - p["forecastAtCompletion"]) / p["budget"]
        crit = [r for r in risks if r["projectId"] == p["id"] and r["status"] != "Closed" and r["rating"] == "Critical"]
        past_end = d(p["plannedEndDate"]) < AS_OF and not p["actualEndDate"]
        reasons = []
        if p["phase"] in ("Closed", "Cancelled", "On Hold"):
            health = "Not applicable"
        else:
            if variance_pct <= -0.10:
                reasons.append(f"Forecast exceeds budget by {abs(variance_pct):.0%}")
            if past_end:
                reasons.append("Planned completion date has passed")
            if max_late > 30:
                reasons.append(f"Milestone overdue by {max_late} days")
            if reasons:
                health = "Critical"
            elif overdue:
                health = "Delayed"
                reasons.append(f"{len(overdue)} milestone(s) overdue (max {max_late} days)")
            elif variance_pct <= -0.03 or crit:
                health = "At Risk"
                if variance_pct <= -0.03:
                    reasons.append(f"Forecast exceeds budget by {abs(variance_pct):.1%}")
                if crit:
                    reasons.append(f"{len(crit)} open critical risk(s)")
            else:
                health = "On Track"
        p["health"] = health
        p["healthReasons"] = reasons
        p["budgetVariance"] = round(p["budget"] - p["forecastAtCompletion"], 2)

    # Stakeholders & RACI for the flagship ------------------------------------
    def first(role):
        return by_role(role)[0]["id"]
    stakeholders = [
        {"personId": directors["CEM"]["id"], "projectRole": "Sponsor", "influence": 5, "interest": 4},
        {"personId": pms[0]["id"], "projectRole": "Project Manager", "influence": 4, "interest": 5},
        {"personId": first("Project Assistant"), "projectRole": "Project Assistant", "influence": 2, "interest": 4},
        {"personId": first("Material Handling Engineer"), "projectRole": "Lead Engineer (Material Handling)", "influence": 4, "interest": 5},
        {"personId": first("Moulding Engineer"), "projectRole": "Moulding representative", "influence": 3, "interest": 4},
        {"personId": first("Production Manager"), "projectRole": "Production (end user)", "influence": 4, "interest": 5},
        {"personId": first("Maintenance Lead"), "projectRole": "Maintenance", "influence": 3, "interest": 3},
        {"personId": first("Quality Engineer"), "projectRole": "Quality", "influence": 2, "interest": 3},
        {"personId": first("Financial Controller"), "projectRole": "Finance", "influence": 4, "interest": 2},
        {"personId": first("Procurement Specialist"), "projectRole": "Procurement", "influence": 3, "interest": 3},
        {"personId": by_role("Portfolio Manager")[0]["id"], "projectRole": "Portfolio Manager", "influence": 5, "interest": 3},
        {"personId": None, "name": "Kestrel Conveyor Systems", "projectRole": "External supplier", "influence": 3, "interest": 4},
    ]
    raci_roles = ["Sponsor", "Project Manager", "Project Assistant", "Lead Engineer (Material Handling)", "Production (end user)",
                  "Maintenance", "Finance", "Procurement", "External supplier"]
    raci = [
        {"activity": "Business case", "assignments": ["A", "R", "C", "C", "C", "I", "C", "I", "-"]},
        {"activity": "Conveyor technical specification", "assignments": ["I", "A", "I", "R", "C", "C", "-", "C", "C"]},
        {"activity": "Supplier selection and order", "assignments": ["I", "A", "I", "C", "-", "-", "C", "R", "C"]},
        {"activity": "Installation planning", "assignments": ["I", "A", "R", "R", "C", "C", "-", "-", "C"]},
        {"activity": "Weekly status reporting", "assignments": ["I", "A", "R", "C", "I", "-", "C", "-", "-"]},
        {"activity": "Risk register maintenance", "assignments": ["I", "A", "R", "C", "C", "C", "C", "C", "-"]},
        {"activity": "Site acceptance test (SAT)", "assignments": ["I", "A", "C", "R", "C", "C", "-", "-", "R"]},
        {"activity": "Handover to operations", "assignments": ["A", "R", "R", "C", "C", "C", "I", "-", "I"]},
    ]
    stage_gates = [
        {"gate": "Initiation Gate", "status": "Passed", "date": "2026-02-22", "criteria": [
            ("Problem statement and scope defined", True), ("Project sponsor assigned", True), ("Initial budget estimate", True)]},
        {"gate": "Planning Gate", "status": "Passed", "date": "2026-04-06", "criteria": [
            ("Business case approved", True), ("Stakeholders identified (RACI)", True), ("Risks assessed", True), ("Resources assigned", True)]},
        {"gate": "Design Gate", "status": "Passed", "date": "2026-07-12", "criteria": [
            ("Technical specification approved", True), ("Layout and safety concept reviewed", True), ("Design review completed", True)]},
        {"gate": "Implementation Gate", "status": "In progress", "date": None, "criteria": [
            ("Procurement completed", True), ("FAT passed", True), ("Installation plan approved by production", False),
            ("Cut-over plan rehearsed", False)]},
        {"gate": "Validation Gate", "status": "Not started", "date": None, "criteria": [
            ("SAT passed at 120 boxes/h for 72 h", False), ("Acceptance criteria satisfied", False), ("Open issues documented", False)]},
        {"gate": "Handover Gate", "status": "Not started", "date": None, "criteria": [
            ("Documentation complete", False), ("Maintenance trained", False), ("Operational owner assigned", False), ("Lessons learned recorded", False)]},
    ]
    stage_gates = [{**g, "criteria": [{"name": n, "done": ok} for n, ok in g["criteria"]]} for g in stage_gates]

    return {
        "meta": {
            "dataset": "BrickOps synthetic demo dataset", "organisation": "BrickWorks Manufacturing Group (fictional)",
            "asOf": iso(AS_OF), "reportingWeek": REPORT_WEEK, "seed": seed, "currency": "EUR",
            "disclaimer": "All organisations, people, sites, equipment, suppliers and figures are fictional and synthetically generated.",
        },
        "sites": sites, "departments": DEPARTMENTS, "people": people, "projects": projects, "milestones": ms_out,
        "costs": costs, "risks": risks, "issues": issues, "changeRequests": crs, "decisions": decisions, "actions": actions,
        "equipment": equipment, "equipmentMetrics": metrics, "snapshots": snapshots,
        "caseStudy": {"projectId": "PRJ-001", "params": CASE, "results": case_results, "stakeholders": stakeholders,
                      "raci": {"roles": raci_roles, "rows": raci}, "stageGates": stage_gates},
    }


# ---------------------------------------------------------------------------
# Power BI star schema export
# ---------------------------------------------------------------------------

def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def export_star_schema(db: dict, out: Path) -> None:
    people = {p["id"]: p for p in db["people"]}
    write_csv(out / "DimSite.csv", [{"SiteKey": s["id"], "Site": s["name"], "Region": s["region"], "Country": s["country"]} for s in db["sites"]])
    write_csv(out / "DimProject.csv", [{
        "ProjectKey": p["id"], "Project": f'{p["id"]} {p["name"]}', "ProjectName": p["name"], "SiteKey": p["siteId"], "Category": p["category"],
        "Priority": p["priority"], "Strategic": "Yes" if p["strategic"] else "No", "Phase": p["phase"], "Health": p["health"],
        "ProjectManager": people[p["projectManagerId"]]["name"], "Sponsor": people[p["sponsorId"]]["name"],
        "StartDate": p["startDate"], "PlannedEndDate": p["plannedEndDate"], "ActualEndDate": p["actualEndDate"] or "",
        "Progress": p["progress"], "Budget": p["budget"], "ForecastAtCompletion": p["forecastAtCompletion"],
    } for p in db["projects"]])
    write_csv(out / "DimEquipment.csv", [{
        "EquipmentKey": e["id"], "SiteKey": e["siteId"], "EquipmentType": e["type"], "Area": e["area"], "Status": e["status"],
        "Manufacturer": e["manufacturer"], "DesignCapacityPerHour": e["designCapacityPerHour"] or "", "CapacityUnit": e["capacityUnit"] or "",
        "Cavities": e.get("cavities", ""), "CycleTimeS": e.get("cycleTimeS", ""),
    } for e in db["equipment"]])
    write_csv(out / "FactCost.csv", [{"TransactionKey": t["id"], "ProjectKey": t["projectId"], "Date": t["date"], "CostCategory": t["category"], "Amount": t["amount"]} for t in db["costs"]])
    write_csv(out / "FactMilestone.csv", [{
        "MilestoneKey": m["id"], "ProjectKey": m["projectId"], "Milestone": m["name"], "IsGate": "Yes" if m["isGate"] else "No",
        "PlannedDate": m["plannedDate"], "ActualDate": m["actualDate"] or "", "Status": m["status"], "DaysLate": "" if m["daysLate"] is None else m["daysLate"],
    } for m in db["milestones"]])
    write_csv(out / "FactRisk.csv", [{
        "RiskKey": r["id"], "ProjectKey": r["projectId"], "Title": r["title"], "Category": r["category"], "Likelihood": r["likelihood"],
        "Impact": r["impact"], "Score": r["score"], "Rating": r["rating"], "ResidualScore": r["residualScore"], "Status": r["status"],
        "Owner": people[r["ownerId"]]["name"], "IdentifiedDate": r["identifiedDate"], "ClosedDate": r["closedDate"] or "",
    } for r in db["risks"]])
    write_csv(out / "FactIssue.csv", [{
        "IssueKey": i["id"], "ProjectKey": i["projectId"], "Title": i["title"], "Severity": i["severity"], "Status": i["status"],
        "RaisedDate": i["raisedDate"], "ResolvedDate": i["resolvedDate"] or "",
    } for i in db["issues"]])
    write_csv(out / "FactChangeRequest.csv", [{
        "ChangeRequestKey": c["id"], "ProjectKey": c["projectId"], "Type": c["type"], "Title": c["title"], "Status": c["status"],
        "CostImpact": c["costImpact"], "ScheduleImpactDays": c["scheduleImpactDays"], "SubmittedDate": c["submittedDate"] or "",
        "DecisionDate": c["decisionDate"] or "", "ApprovalLeadTimeDays": "" if c["approvalLeadTimeDays"] is None else c["approvalLeadTimeDays"],
    } for c in db["changeRequests"]])
    write_csv(out / "FactEquipmentMonth.csv", [{
        "EquipmentKey": m["equipmentId"], "Month": m["month"], "PlannedHours": m["plannedHours"], "RunHours": m["runHours"],
        "PlannedDowntimeHours": m["plannedDowntimeHours"], "UnplannedDowntimeHours": m["unplannedDowntimeHours"],
        "BlockedHours": m["blockedHours"], "Output": m["output"], "DesignOutput": m["designOutput"], "Rejects": m["rejects"], "Unit": m["unit"],
    } for m in db["equipmentMetrics"]])
    write_csv(out / "FactProjectSnapshot.csv", [{
        "Week": s["week"], "SnapshotDate": s["date"], "ProjectKey": s["projectId"], "ActualCostToDate": s["actualCost"],
        "MilestonesCompleted": s["milestonesCompleted"], "MilestonesOverdue": s["milestonesOverdue"], "OpenRisks": s["openRisks"],
        "OpenCriticalRisks": s["openCriticalRisks"],
    } for s in db["snapshots"]])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    db = build(args.seed)
    out = ROOT / "data" / "output"
    out.mkdir(parents=True, exist_ok=True)
    (out / "brickops.json").write_text(json.dumps(db, indent=1, ensure_ascii=False), encoding="utf-8")
    export_star_schema(db, ROOT / "analytics" / "power-bi" / "data")
    print(f"projects={len(db['projects'])} milestones={len(db['milestones'])} costs={len(db['costs'])} risks={len(db['risks'])} "
          f"issues={len(db['issues'])} crs={len(db['changeRequests'])} equipment={len(db['equipment'])} metrics={len(db['equipmentMetrics'])}")


if __name__ == "__main__":
    main()
