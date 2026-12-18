"""Generate the reference pages from the Power BI project and the dataset.

Nothing here is typed by hand: measures, tables and relationships come from the semantic model
(model.bim), "shown on" comes from the report definition, and row counts and example values come
from the CSV files. `check()` returns the places where those sources disagree.
"""

from __future__ import annotations

import csv
import importlib.util
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

PBI = "analytics/power-bi"
MODEL = f"{PBI}/pbip/BrickOps.SemanticModel/model.bim"
REPORT = f"{PBI}/pbip/BrickOps.Report/definition/pages"
KPI_DICTIONARY = "docs/KPI_DICTIONARY.md"
DATASET = "data/output/brickops.json"
GITHUB = "https://github.com/tomasz-grzeskowiak/brickops/blob/main"

VISUALS = {
    "card": "Card", "slicer": "Slicer", "lineChart": "Line chart", "tableEx": "Table", "pivotTable": "Matrix",
    "clusteredBarChart": "Bar chart", "clusteredColumnChart": "Column chart", "donutChart": "Donut chart",
}
TYPES = {"string": "Text", "double": "Decimal", "int64": "Whole number", "dateTime": "Date"}


# --------------------------------------------------------------------------
# Reading the sources
# --------------------------------------------------------------------------


@dataclass
class Measure:
    name: str
    folder: str
    description: str
    fmt: str
    dax: str
    measures: list[str] = field(default_factory=list)  # measures used in the formula
    columns: list[tuple[str, str]] = field(default_factory=list)  # (table, column) used in the formula
    tables: list[str] = field(default_factory=list)  # tables used without a column

    @property
    def anchor(self) -> str:
        return slug(self.name)


@dataclass
class Visual:
    page: str
    kind: str
    title: str
    measures: list[str]
    columns: list[tuple[str, str]]


@dataclass
class Model:
    tables: dict[str, dict]
    relationships: list[dict]
    measures: dict[str, Measure]
    pages: dict[str, str]  # page id -> display name, in report order
    visuals: list[Visual]
    rows: dict[str, list[dict]]  # table -> CSV rows
    kpis: dict[str, tuple[str, str]]  # KPI dictionary: name -> (definition, format)
    data: dict

    @property
    def folders(self) -> list[str]:
        return list(dict.fromkeys(m.folder for m in self.measures.values()))

    def used_by(self, name: str) -> list[str]:
        return [m.name for m in self.measures.values() if name in m.measures]

    def shown_on(self, name: str) -> list[Visual]:
        return [v for v in self.visuals if name in v.measures]


def slug(text: str) -> str:
    text = text.lower().replace("%", " pct")
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def joined(expression) -> str:
    return "\n".join(expression) if isinstance(expression, list) else expression


def parse_dax(dax: str, table_names) -> tuple[list[str], list[tuple[str, str]], list[str]]:
    """Split the references of a formula into measures, columns and whole tables."""
    dax = re.sub(r'"[^"]*"', '""', dax)
    columns = re.findall(r"(\w+)\[([^\]]+)\]", dax)
    measures = re.findall(r"(?<!\w)\[([^\]]+)\]", dax)
    tables = [t for t in re.findall(r"\b(\w+)\b(?!\s*\[)", dax) if t in table_names]
    return tuple(list(dict.fromkeys(x)) for x in (measures, columns, tables))


def fields(node) -> tuple[list[str], list[tuple[str, str]]]:
    """Measures and columns used anywhere in a visual definition."""
    measures, columns = [], []

    def walk(n):
        if isinstance(n, list):
            for x in n:
                walk(x)
        elif isinstance(n, dict):
            for kind in ("Measure", "Column"):
                ref = n.get(kind)
                if isinstance(ref, dict) and "Property" in ref:
                    entity = ref["Expression"].get("SourceRef", {}).get("Entity")
                    if kind == "Measure":
                        measures.append(ref["Property"])
                    elif entity:
                        columns.append((entity, ref["Property"]))
            for x in n.values():
                walk(x)

    walk(node)
    return list(dict.fromkeys(measures)), list(dict.fromkeys(columns))


def visual_title(visual: dict) -> str:
    try:
        return visual["visualContainerObjects"]["title"][0]["properties"]["text"]["expr"]["Literal"]["Value"].strip("'")
    except (KeyError, IndexError):
        return ""


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def load(root: Path) -> Model:
    bim = read_json(root / MODEL)["model"]
    tables = {t["name"]: t for t in bim["tables"]}
    measures = {}
    for m in tables["_Measures"]["measures"]:
        dax = joined(m["expression"])
        used, columns, whole = parse_dax(dax, tables)
        measures[m["name"]] = Measure(m["name"], m.get("displayFolder", ""), m.get("description", ""), m.get("formatString", ""),
                                      dax, used, columns, whole)

    pages, visuals = {}, []
    for page_id in read_json(root / REPORT / "pages.json")["pageOrder"]:
        page_dir = root / REPORT / page_id
        pages[page_id] = read_json(page_dir / "page.json")["displayName"]
        for path in sorted(page_dir.glob("visuals/*/visual.json")):
            visual = read_json(path)["visual"]
            used, columns = fields(visual)
            if used or columns:
                visuals.append(Visual(page_id, visual["visualType"], visual_title(visual), used, columns))

    rows = {}
    for path in sorted((root / PBI / "data").glob("*.csv")):
        with path.open(encoding="utf-8-sig", newline="") as f:
            rows[path.stem] = list(csv.DictReader(f))

    kpis = {}
    for line in (root / KPI_DICTIONARY).read_text(encoding="utf-8").splitlines():
        match = re.match(r"^\| ([^|]+) \| (.+) \| `([^`]+)` \|$", line)
        if match:
            kpis[match[1].strip()] = (match[2].strip(), match[3])
    return Model(tables, bim["relationships"], measures, pages, visuals, rows, kpis, read_json(root / DATASET))


# --------------------------------------------------------------------------
# Consistency checks
# --------------------------------------------------------------------------


def check(model: Model) -> list[str]:
    problems = []
    columns = {(t, c["name"]) for t, table in model.tables.items() for c in table["columns"]}

    for m in model.measures.values():
        if not m.description:
            problems.append(f"measure [{m.name}] has no description")
        problems += [f"measure [{m.name}] uses unknown measure [{x}]" for x in m.measures if x not in model.measures]
        problems += [f"measure [{m.name}] uses unknown column {t}[{c}]" for t, c in m.columns if (t, c) not in columns]
        if m.name not in model.kpis:
            problems.append(f"measure [{m.name}] is missing from {KPI_DICTIONARY}")
        elif model.kpis[m.name] != (m.description, m.fmt):
            problems.append(f"measure [{m.name}] is described differently in {KPI_DICTIONARY}")
    problems += [f"{KPI_DICTIONARY} defines {k!r}, which is not a measure" for k in model.kpis if k not in model.measures]

    for v in model.visuals:
        where = f"report page {model.pages[v.page]}, {v.title or v.kind}"
        problems += [f"{where}: unknown measure [{x}]" for x in v.measures if x not in model.measures]
        problems += [f"{where}: unknown column {t}[{c}]" for t, c in v.columns if (t, c) not in columns]

    for name, table in model.tables.items():
        if not table.get("description"):
            problems.append(f"table {name} has no description")
        if model.rows.get(name) and list(model.rows[name][0]) != [c["name"] for c in table["columns"]]:
            problems.append(f"{name}.csv columns differ from the semantic model")
    return problems


# --------------------------------------------------------------------------
# Markdown helpers
# --------------------------------------------------------------------------


def cell(text) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def table(header: list[str], rows: list[list]) -> list[str]:
    lines = ["| " + " | ".join(header) + " |", "|" + " --- |" * len(header)]
    return lines + ["| " + " | ".join(cell(c) for c in r) + " |" for r in rows] + [""]


def generated(source: str) -> list[str]:
    name = source.rsplit("/", 1)[-1]
    return [f'<p class="generated">Generated from <a href="{GITHUB}/{source}"><code>{name}</code></a> when the site is built.</p>', ""]


def measure_link(model: Model, name: str, prefix: str = "") -> str:
    m = model.measures[name]
    return f"[{name}]({prefix}{slug(m.folder)}.md#{m.anchor})"


# --------------------------------------------------------------------------
# Pages
# --------------------------------------------------------------------------


def measures_index(model: Model) -> str:
    lines = ["# Measures", ""] + generated(MODEL)
    lines += [f"The report uses {len(model.measures)} DAX measures in {len(model.folders)} display folders. "
              "Open a measure to see its formula, what it is built from and which report pages show it.", ""]
    for folder in model.folders:
        lines += [f"## {folder}", ""]
        lines += table(["Measure", "Definition"],
                       [[measure_link(model, m.name), m.description] for m in model.measures.values() if m.folder == folder])
    return "\n".join(lines)


def measures_page(model: Model, folder: str) -> str:
    lines = [f"# {folder} measures", ""] + generated(MODEL)
    for m in (x for x in model.measures.values() if x.folder == folder):
        lines += [f"## {m.name} {{ #{m.anchor} }}", "", m.description, "", "```dax", f"{m.name} =", m.dax, "```", ""]
        built = [measure_link(model, x) for x in m.measures if x in model.measures]
        built += [f"[`{t}[{c}]`](../tables.md#{slug(t)})" for t, c in m.columns]
        built += [f"[`{t}`](../tables.md#{slug(t)})" for t in m.tables]
        facts = [("Format", f"`{m.fmt}`"), ("Built from", ", ".join(built))]
        used = model.used_by(m.name)
        if used:
            facts.append(("Used by", ", ".join(measure_link(model, x) for x in used)))
        shown = list(dict.fromkeys(v.page for v in model.shown_on(m.name)))
        facts.append(("Shown on", ", ".join(f"[{model.pages[p]}](../report-pages.md#{p})" for p in shown)
                      or "No report page yet. The measure is available for new visuals."))
        lines += [f"- **{k}:** {v}" for k, v in facts] + [""]
    return "\n".join(lines)


def example(model: Model, name: str, column: str) -> str:
    """All values of a short category list, otherwise the first value found."""
    values = [r[column] for r in model.rows.get(name, []) if r.get(column)]
    distinct = list(dict.fromkeys(values))
    is_text = next(c for c in model.tables[name]["columns"] if c["name"] == column)["dataType"] == "string"
    if is_text and 1 < len(distinct) <= 10 and len(values) >= len(distinct) * 2:
        return ", ".join(distinct)
    return f"`{distinct[0]}`" if distinct else ""


def tables_page(model: Model) -> str:
    shown = {n: t for n, t in model.tables.items() if n != "_Measures"}
    date_keys = {(r["fromTable"], r["fromColumn"]): r for r in model.relationships}
    lines = ["# Tables and columns", ""] + generated(MODEL)
    lines += ["Dimensions describe things: sites, projects, equipment and dates. Facts record what happened to them. "
              "The [data model](data-model.md) page shows how they connect.", ""]
    lines += table(["Table", "Content", "Rows"],
                   [[f"[{n}](#{slug(n)})", t["description"], f"{len(model.rows[n]):,}" if n in model.rows else "Calculated"]
                    for n, t in shown.items()])
    for name, t in shown.items():
        lines += [f"## {name} {{ #{slug(name)} }}", "", t["description"], ""]
        rows = []
        for c in t["columns"]:
            rel = date_keys.get((name, c["name"]))
            values = f"Key to [{rel['toTable']}](#{slug(rel['toTable'])})" if rel else example(model, name, c["name"])
            if rel and rel.get("isActive") is False:
                values += " (inactive)"
            used = [measure_link(model, m.name, "measures/") for m in model.measures.values() if (name, c["name"]) in m.columns]
            rows.append([f"`{c['name']}`", TYPES.get(c["dataType"], c["dataType"]), values, ", ".join(used)])
        lines += table(["Column", "Type", "Values", "Used by"], rows)
        if name in model.rows:
            lines += [f"Source: [`{name}.csv`]({GITHUB}/{PBI}/data/{name}.csv), loaded by [`{name}.pq`]({GITHUB}/{PBI}/power-query/{name}.pq).", ""]
    return "\n".join(lines)


def data_model_page(model: Model) -> str:
    inactive = [r for r in model.relationships if r.get("isActive") is False]
    dates = [r for r in model.relationships if r["toTable"] == "DimDate"]
    lines = ["# Data model", ""] + generated(MODEL)
    lines += [f"A star schema with {len(model.tables) - 1} tables and {len(model.relationships)} relationships, "
              f"{len(inactive)} of them inactive. The diagram leaves out `DimDate`, which is listed below it.", ""]
    lines += ["```mermaid", "flowchart LR"]
    lines += [f"    {r['toTable']} -->|{r['toColumn']}| {r['fromTable']}" for r in model.relationships if r["toTable"] != "DimDate"]
    lines += ["```", "", "An arrow runs from the one side to the many side, which is also the direction a filter travels.", "",
              "## Dates", "", "`DimDate` is marked as the date table. A measure must switch an inactive relationship on before it can use that date.", ""]
    lines += table(["Table", "Date column", "Relationship"],
                   [[f"[{r['fromTable']}](tables.md#{slug(r['fromTable'])})", f"`{r['fromColumn']}`", "Inactive" if r in inactive else "Active"] for r in dates])
    lines += ["## All relationships", ""]
    lines += table(["From (many)", "To (one)", "Active"],
                   [[f"`{r['fromTable']}[{r['fromColumn']}]`", f"`{r['toTable']}[{r['toColumn']}]`", "No" if r in inactive else "Yes"]
                    for r in model.relationships])
    return "\n".join(lines)


def report_pages_page(model: Model) -> str:
    lines = ["# Report pages", ""] + generated(f"{REPORT}/pages.json")
    lines += ["What each page of the Power BI report shows, and which measure is behind every card, chart and table.", ""]
    for page_id, title in model.pages.items():
        visuals = [v for v in model.visuals if v.page == page_id]
        lines += [f"## {title} {{ #{page_id} }}", ""]
        lines += [f"![{title} page of the Power BI report](../assets/powerbi-{slug(title)}.png)", ""]
        slicers = [f"{v.title} (`{v.columns[0][0]}[{v.columns[0][1]}]`)" for v in visuals if v.kind == "slicer"]
        if slicers:
            lines += ["**Filters:** " + ", ".join(slicers), ""]
        cards = [measure_link(model, m, "measures/") for v in visuals if v.kind == "card" for m in v.measures]
        if cards:
            lines += ["**Cards:** " + ", ".join(cards), ""]
        rows = [[v.title, VISUALS.get(v.kind, v.kind),
                 ", ".join(measure_link(model, m, "measures/") for m in v.measures),
                 ", ".join(f"`{t}[{c}]`" for t, c in v.columns)] for v in visuals if v.kind not in ("slicer", "card")]
        lines += table(["Visual", "Type", "Measures", "Columns"], rows)
    return "\n".join(lines)


def pages(model: Model) -> dict[str, tuple[str, str]]:
    """Page path -> (Markdown, source file in the repository)."""
    result = {
        "reference/measures/index.md": (measures_index(model), MODEL),
        "reference/tables.md": (tables_page(model), MODEL),
        "reference/data-model.md": (data_model_page(model), MODEL),
        "reference/report-pages.md": (report_pages_page(model), f"{REPORT}/pages.json"),
    }
    for folder in model.folders:
        result[f"reference/measures/{slug(folder)}.md"] = (measures_page(model, folder), MODEL)
    return result


# --------------------------------------------------------------------------
# Values for the hand-written pages: {{ name }}
# --------------------------------------------------------------------------


def risk_bands(root: Path) -> list[tuple[int, str]]:
    spec = importlib.util.spec_from_file_location("brickops_calc", root / "data" / "generator" / "calc.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module.RISK_BANDS


def values(model: Model, root: Path) -> dict[str, str]:
    d = model.data
    bands = risk_bands(root)

    def rating(score: int) -> str:
        return next(name for minimum, name in bands if score >= minimum)

    def badge(score: int) -> str:
        return f'<span class="rating {rating(score).lower()}">{score} {rating(score)}</span>'

    matrix = table(["Likelihood"] + [f"Impact {i}" for i in range(1, 6)],
                   [[f"**{likelihood}**"] + [badge(likelihood * i) for i in range(1, 6)] for likelihood in range(5, 0, -1)])

    order = ["Critical", "Delayed", "At Risk"]
    attention = sorted((p for p in d["projects"] if p["health"] in order), key=lambda p: (order.index(p["health"]), p["id"]))
    health = table(["Project", "Health", "Why"], [[f"{p['id']} {p['name']}", p["health"], "; ".join(p["healthReasons"])] for p in attention])

    return {
        "projects": str(len(d["projects"])),
        "active_projects": str(sum(p["phase"] not in ("Closed", "Cancelled", "On Hold") for p in d["projects"])),
        "attention_projects": str(len(attention)),
        "measures": str(len(model.measures)),
        "tables": str(len(model.tables) - 1),
        "report_pages": str(len(model.pages)),
        "as_of": d["meta"]["asOf"],
        "attention_table": "\n".join(health),
        "risk_matrix": "\n".join(matrix),
    }
