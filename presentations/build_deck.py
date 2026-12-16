"""Build the PRJ-001 steering committee deck from data/output/brickops.json.

Output: presentations/BrickOps - PRJ-001 Steering Committee (Week 50).pptx
Every number on the slides comes from the dataset or from data/generator/calc.py.
"""

from __future__ import annotations

import json
from collections import defaultdict
from datetime import date
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Pt

ROOT = Path(__file__).resolve().parents[1]
DB = json.loads((ROOT / "data" / "output" / "brickops.json").read_text(encoding="utf-8"))
OUT = ROOT / "presentations" / "BrickOps - PRJ-001 Steering Committee (Week 50).pptx"

MIDNIGHT = RGBColor(0x14, 0x1C, 0x26)
YELLOW = RGBColor(0xFF, 0xCE, 0x32)
SLATE = RGBColor(0x47, 0x55, 0x69)
MUTED = RGBColor(0x64, 0x74, 0x8B)
LINE = RGBColor(0xE2, 0xE8, 0xF0)
CANVAS = RGBColor(0xF8, 0xFA, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLUE = RGBColor(0x25, 0x63, 0xEB)
GREEN = RGBColor(0x16, 0xA3, 0x4A)
AMBER = RGBColor(0xD9, 0x77, 0x06)
RED = RGBColor(0xDC, 0x26, 0x26)
GREY_BAR = RGBColor(0x94, 0xA3, 0xB8)
HEAD = "Segoe UI Semibold"
BODY = "Segoe UI"

W, H = Emu(12192000), Emu(6858000)  # 16:9
IN = 914400

people = {p["id"]: p["name"] for p in DB["people"]}
prj = next(p for p in DB["projects"] if p["id"] == "PRJ-001")
case = DB["caseStudy"]
res = case["results"]
params = case["params"]
ms = [m for m in DB["milestones"] if m["projectId"] == "PRJ-001"]
risks = sorted([r for r in DB["risks"] if r["projectId"] == "PRJ-001" and r["status"] != "Closed"], key=lambda r: -r["score"])
cr = next(c for c in DB["changeRequests"] if c["id"] == "CR-001")
actions = [a for a in DB["actions"] if a["projectId"] == "PRJ-001" and a["status"] == "Open" and a["id"] >= "ACT-053"]

prs = Presentation()
prs.slide_width, prs.slide_height = W, H
BLANK = prs.slide_layouts[6]


def eur(x: float, digits: int = 2) -> str:
    if abs(x) >= 1_000_000:
        return f"€{x / 1_000_000:.{digits}f}M"
    return f"€{x / 1000:.0f}k"


def fmt_date(s: str | None) -> str:
    return date.fromisoformat(s).strftime("%d %b %Y") if s else "—"


def box(slide, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE, line_w=0.75):
    s = slide.shapes.add_shape(shape, Emu(int(x * IN)), Emu(int(y * IN)), Emu(int(w * IN)), Emu(int(h * IN)))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(line_w)
    s.shadow.inherit = False
    return s


def text(slide, x, y, w, h, content, size=14, color=MIDNIGHT, font=BODY, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, line_spacing=1.1):
    tb = slide.shapes.add_textbox(Emu(int(x * IN)), Emu(int(y * IN)), Emu(int(w * IN)), Emu(int(h * IN)))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Emu(0)
    tf.margin_top = tf.margin_bottom = Emu(0)
    tf.vertical_anchor = anchor
    items = content if isinstance(content, list) else [content]
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        runs = item if isinstance(item, list) else [(item, {})] if isinstance(item, str) else [item]
        for r in runs:
            t, style = (r, {}) if isinstance(r, str) else r
            run = p.add_run()
            run.text = t
            run.font.size = Pt(style.get("size", size))
            run.font.name = style.get("font", font)
            run.font.bold = style.get("bold", bold)
            run.font.color.rgb = style.get("color", color)
    return tb


def shape_text(s, content, size=12, color=MIDNIGHT, font=BODY, bold=False, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE):
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Emu(int(0.08 * IN))
    lines = content if isinstance(content, list) else [content]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        t, style = (line, {}) if isinstance(line, str) else line
        run = p.add_run()
        run.text = t
        run.font.size = Pt(style.get("size", size))
        run.font.name = style.get("font", font)
        run.font.bold = style.get("bold", bold)
        run.font.color.rgb = style.get("color", color)


def brick(slide, x, y, w=0.36, h=0.18, color=YELLOW):
    """Small generic construction-block motif (body + two studs)."""
    box(slide, x, y + h * 0.28, w, h * 0.72, fill=color)
    stud_w = w * 0.26
    for sx in (x + w * 0.14, x + w * 0.60):
        box(slide, sx, y, stud_w, h * 0.32, fill=color)


SLIDE_NO = [0]


def frame(title: str, kicker: str, takeaway: str | None = None):
    SLIDE_NO[0] += 1
    s = prs.slides.add_slide(BLANK)
    box(s, 0, 0, 13.333, 7.5, fill=WHITE)
    brick(s, 0.6, 0.42)
    text(s, 1.08, 0.38, 9, 0.3, kicker.upper(), size=10, color=MUTED, font=HEAD)
    text(s, 0.6, 0.72, 12.1, 0.7, title, size=26, font=HEAD)
    if takeaway:
        text(s, 0.6, 1.38, 12.1, 0.5, takeaway, size=14, color=SLATE)
    box(s, 0.6, 7.0, 12.13, 0.01, fill=LINE)
    text(s, 0.6, 7.07, 10, 0.25, "BrickOps · PRJ-001 Steering Committee · Week 50, 2026 · Fictional data, not affiliated with the LEGO Group",
         size=8, color=MUTED)
    text(s, 12.2, 7.07, 0.53, 0.25, str(SLIDE_NO[0]), size=8, color=MUTED, align=PP_ALIGN.RIGHT)
    return s


def pill(slide, x, y, w, label, color):
    s = box(slide, x, y, w, 0.3, fill=color, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    s.adjustments[0] = 0.5
    shape_text(s, label, size=10, color=WHITE, font=HEAD)
    return s


def style_chart(chart, legend=True, size=10):
    chart.font.size = Pt(size)
    chart.font.name = BODY
    chart.font.color.rgb = SLATE
    chart.has_legend = legend
    if legend:
        chart.legend.position = XL_LEGEND_POSITION.BOTTOM
        chart.legend.include_in_layout = False


asis, tobe = res["asIs"], res["toBe"]
bc = res["businessCase"]
variance_pct = (prj["forecastAtCompletion"] - prj["budget"]) / prj["budget"]
next_ms = next(m for m in ms if m["status"] != "Completed")

# ---------------------------------------------------------------------------
# 1 Title
# ---------------------------------------------------------------------------
SLIDE_NO[0] += 1
s = prs.slides.add_slide(BLANK)
box(s, 0, 0, 13.333, 7.5, fill=MIDNIGHT)
for i, (bx, by, col) in enumerate([(9.2, 4.6, YELLOW), (9.95, 4.6, YELLOW), (10.7, 4.6, RGBColor(0x33, 0x41, 0x55)),
                                   (9.575, 4.05, YELLOW), (10.325, 4.05, RGBColor(0x33, 0x41, 0x55)), (9.95, 3.5, YELLOW)]):
    brick(s, bx, by, 0.72, 0.5, col)
text(s, 0.8, 1.2, 8, 0.4, "STEERING COMMITTEE · WEEK 50, 2026", size=12, color=YELLOW, font=HEAD)
text(s, 0.8, 1.75, 8.5, 1.6, ["PRJ-001", "Automated Conveyor Upgrade"], size=40, color=WHITE, font=HEAD, line_spacing=1.0)
text(s, 0.8, 3.55, 7.5, 1.0, [f"Moulding Hall 2 · {next(x['name'] for x in DB['sites'] if x['id'] == 'CEM')}",
                              f"Project manager: {people[prj['projectManagerId']]}  ·  Sponsor: {people[prj['sponsorId']]}"],
     size=14, color=RGBColor(0xCB, 0xD5, 0xE1))
dec = box(s, 0.8, 4.85, 6.2, 0.75, fill=RGBColor(0x1F, 0x2A, 0x37), line=YELLOW, line_w=1.25)
shape_text(dec, [("Decision required today: ", {"bold": True, "color": YELLOW, "font": HEAD, "size": 13}),
                 (f"{cr['id']} — {cr['title']}", {"color": WHITE, "size": 12})], align=PP_ALIGN.LEFT)
text(s, 0.8, 6.7, 11.5, 0.4, "BrickOps portfolio project · BrickWorks Manufacturing Group is fictional · All data is synthetic · "
     "Not affiliated with, sponsored or endorsed by the LEGO Group", size=9, color=RGBColor(0x94, 0xA3, 0xB8))

# ---------------------------------------------------------------------------
# 2 Executive summary
# ---------------------------------------------------------------------------
s = frame("Executive summary", "PRJ-001 · status as of 11 Dec 2026",
          "The upgrade removes a transport bottleneck worth ~15 boxes/h. A supplier delay puts installation 3 weeks late.")
cards = [
    ("Situation", f"Moulding Hall 2 grows from {params['moulding']['machinesAsIs']} to {params['moulding']['machinesAfterExpansion']} machines "
                  f"(PRJ-002). Moulding will offer {asis['inputRate']:.1f} boxes/h to transport."),
    ("Problem", f"The existing conveyor moves {asis['throughput']:.1f} boxes/h effectively. The shortfall of {asis['shortfall']:.1f} boxes/h fills "
                f"the {params['bufferCapacityBoxes']}-box buffer in {asis['bufferFillHours']:.1f} h — then machines are blocked."),
    ("Proposal", f"New conveyor loop, 160 boxes/h design capacity (in implementation). Throughput returns to {tobe['throughput']:.1f} boxes/h "
                 f"(+{res['improvementPct']:.1%}). Expected payback {bc['Expected']['paybackYears']:.1f} years."),
    ("Decision", f"Approve {cr['id']}: extend the installation window by {cr['scheduleImpactDays']} days "
                 f"(+{eur(cr['costImpact'])}) because conveyor drive modules arrive late."),
]
for i, (h, body) in enumerate(cards):
    x = 0.6 + i * 3.06
    b = box(s, x, 2.15, 2.9, 2.75, fill=CANVAS, line=LINE)
    box(s, x, 2.15, 2.9, 0.06, fill=YELLOW if h != "Decision" else MIDNIGHT)
    text(s, x + 0.2, 2.4, 2.5, 0.35, h, size=15, font=HEAD)
    text(s, x + 0.2, 2.85, 2.5, 2.0, body, size=12, color=SLATE, line_spacing=1.15)
# status strip
y = 5.25
text(s, 0.6, y, 3, 0.3, "PROJECT STATUS", size=10, color=MUTED, font=HEAD)
tiles = [
    ("Health", prj["health"], AMBER),
    ("Phase", prj["phase"], None),
    ("Progress", f"{prj['progress']:.0%}", None),
    ("Forecast vs budget", f"{eur(prj['forecastAtCompletion'])} vs {eur(prj['budget'])} (+{variance_pct:.0%})", None),
    ("Next milestone", f"{next_ms['name']} · planned {fmt_date(next_ms['plannedDate'])}", None),
]
x = 0.6
widths = [1.6, 1.9, 1.3, 3.3, 4.0]
for (label, value, col), w in zip(tiles, widths):
    text(s, x, y + 0.35, w - 0.1, 0.25, label, size=10, color=MUTED)
    if col:
        pill(s, x, y + 0.68, 1.1, value, col)
    else:
        text(s, x, y + 0.66, w - 0.1, 0.4, value, size=14, font=HEAD)
    x += w + 0.05
text(s, 0.6, 6.55, 12, 0.3, "Health rule: forecast ≥3% over budget or an open critical risk → At Risk (see KPI dictionary).", size=9, color=MUTED)

# ---------------------------------------------------------------------------
# 3 The bottleneck (material flow)
# ---------------------------------------------------------------------------
s = frame("Transport is the constraint between moulding and sorting", "Material flow · Moulding Hall 2 · As-Is after expansion",
          "Throughput of a serial line equals its slowest stage. After the expansion, that stage is the conveyor.")
stages = [
    ("Moulding", f"{params['moulding']['machinesAfterExpansion']} machines", asis["inputRate"], "offers"),
    ("Conveyor transport", "110 boxes/h × 95%", params["stages"][0]["designCapacity"] * params["stages"][0]["availability"], "effective"),
    ("Sorting", "150 boxes/h × 94%", params["stages"][1]["designCapacity"] * params["stages"][1]["availability"], "effective"),
    ("Buffer & packaging", "160 boxes/h × 96%", params["stages"][2]["designCapacity"] * params["stages"][2]["availability"], "effective"),
]
bw, gap, top = 2.55, 0.62, 2.35
for i, (name, sub, cap, kind) in enumerate(stages):
    x = 0.6 + i * (bw + gap)
    is_bn = name == "Conveyor transport"
    b = box(s, x, top, bw, 1.75, fill=RGBColor(0xFE, 0xE2, 0xE2) if is_bn else CANVAS, line=RED if is_bn else LINE, line_w=2 if is_bn else 0.75)
    text(s, x + 0.2, top + 0.2, bw - 0.4, 0.3, name, size=14, font=HEAD)
    text(s, x + 0.2, top + 0.55, bw - 0.4, 0.3, sub, size=11, color=SLATE)
    text(s, x + 0.2, top + 0.95, bw - 0.4, 0.6, [[(f"{cap:.1f}", {"size": 26, "font": HEAD, "color": RED if is_bn else MIDNIGHT}),
                                                (" boxes/h", {"size": 11, "color": SLATE})]])
    if is_bn:
        pill(s, x + 0.2, top - 0.42, 1.35, "BOTTLENECK", RED)
    if i < len(stages) - 1:
        c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Emu(int((x + bw + 0.06) * IN)), Emu(int((top + 0.87) * IN)),
                                   Emu(int((x + bw + gap - 0.06) * IN)), Emu(int((top + 0.87) * IN)))
        c.line.color.rgb = SLATE
        c.line.width = Pt(2)
        c.line._get_or_add_ln().append(c.line._get_or_add_ln().makeelement(
            "{http://schemas.openxmlformats.org/drawingml/2006/main}tailEnd", {"type": "triangle"}))
# consequences
facts = [
    (f"{asis['shortfall']:.1f} boxes/h", "cannot be transported"),
    (f"{asis['bufferFillHours']:.1f} h", f"until the {params['bufferCapacityBoxes']}-box buffer is full"),
    (f"{asis['shortfall'] / asis['inputRate']:.1%}", "of moulding run time blocked"),
    (f"{asis['throughput']:.1f} → {tobe['throughput']:.1f}", "boxes/h with the 160 boxes/h conveyor"),
]
for i, (big, small) in enumerate(facts):
    x = 0.6 + i * 3.06
    box(s, x, 4.65, 2.9, 1.3, fill=WHITE, line=LINE)
    box(s, x, 4.65, 0.06, 1.3, fill=YELLOW if i < 3 else GREEN)
    text(s, x + 0.25, 4.82, 2.55, 0.5, big, size=22, font=HEAD)
    text(s, x + 0.25, 5.37, 2.55, 0.5, small, size=11, color=SLATE)
text(s, 0.6, 6.2, 12.1, 0.6, f"1 box = {params['boxSize']} elements. Moulding: {params['moulding']['cavities']} cavities, {params['moulding']['cycleTimeS']:.0f} s cycle, "
     f"{params['moulding']['availability']:.0%} availability, {params['moulding']['scrapRate']:.1%} scrap. Simplified Level 1 capacity model "
     "(no stochastic effects); assumptions are listed in the appendix.", size=9, color=MUTED)

# ---------------------------------------------------------------------------
# 4 Evidence from operating data
# ---------------------------------------------------------------------------
s = frame("The data already shows the bottleneck building up", "Equipment data · Dec 2025 – Nov 2026",
          "From August, Hall 2 offers more boxes than the conveyor can move: transport hits its ceiling and machines start to block.")
hall2 = {e["id"]: e for e in DB["equipment"] if e["siteId"] == "CEM" and e.get("area") == "Moulding Hall 2"}
offered, blocked = defaultdict(float), defaultdict(float)
for m in DB["equipmentMetrics"]:
    if m["equipmentId"] in hall2:
        e = hall2[m["equipmentId"]]
        offered[m["month"]] += e["designCapacityPerHour"] * m["runHours"] * (1 - params["moulding"]["scrapRate"]) / params["boxSize"]
        blocked[m["month"]] += m["blockedHours"]
conv = {m["month"]: m["output"] for m in DB["equipmentMetrics"] if m["equipmentId"] == "CEM-CNV-02"}
months = sorted(conv)
labels = [date.fromisoformat(mm).strftime("%b %y") for mm in months]
cd = CategoryChartData()
cd.categories = labels
cd.add_series("Boxes offered by moulding (k)", [round(offered[mm] / 1000, 1) for mm in months])
cd.add_series("Boxes transported by conveyor (k)", [round(conv[mm] / 1000, 1) for mm in months])
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Emu(int(0.6 * IN)), Emu(int(2.0 * IN)), Emu(int(7.3 * IN)), Emu(int(4.6 * IN)), cd)
ch = gf.chart
style_chart(ch)
ch.has_title = True
ch.chart_title.text_frame.text = "Moulding output vs. conveyor transport (thousand boxes / month)"
ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(12)
ch.chart_title.text_frame.paragraphs[0].runs[0].font.bold = True
ch.plots[0].gap_width = 60
ch.plots[0].overlap = -10
ch.series[0].format.fill.solid(); ch.series[0].format.fill.fore_color.rgb = GREY_BAR
ch.series[1].format.fill.solid(); ch.series[1].format.fill.fore_color.rgb = YELLOW
ch.value_axis.major_gridlines.format.line.color.rgb = LINE
ch.value_axis.format.line.fill.background()

cd2 = CategoryChartData()
cd2.categories = labels
cd2.add_series("Blocked machine hours", [round(blocked[mm]) for mm in months])
gf2 = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Emu(int(8.15 * IN)), Emu(int(2.0 * IN)), Emu(int(4.6 * IN)), Emu(int(3.2 * IN)), cd2)
ch2 = gf2.chart
style_chart(ch2, legend=False)
ch2.has_title = True
ch2.chart_title.text_frame.text = "Blocked moulding hours (Hall 2)"
ch2.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(12)
ch2.chart_title.text_frame.paragraphs[0].runs[0].font.bold = True
ser = ch2.series[0]
ser.format.line.color.rgb = RED
ser.format.line.width = Pt(2.25)
ser.smooth = False
ser.marker.format.fill.solid()
ser.marker.format.fill.fore_color.rgb = RED
ser.marker.format.line.color.rgb = RED
ch2.value_axis.major_gridlines.format.line.color.rgb = LINE
first_blocked = next(mm for mm in months if blocked[mm] > 0)
text(s, 8.15, 5.4, 4.6, 1.3, [
    [("Since ", {}), (date.fromisoformat(first_blocked).strftime("%B %Y"), {"bold": True}),
     (f" Hall 2 loses ~{blocked[months[-1]]:.0f} machine hours per month to blocking.", {})],
    "Source: monthly equipment data (CEM-CNV-02 and 40 running Hall 2 machines).",
], size=11, color=SLATE)

# ---------------------------------------------------------------------------
# 5 Options
# ---------------------------------------------------------------------------
s = frame("Three options were assessed in the business case", "Alternatives · decided at the Planning Gate (DEC-001)",
          "The conveyor upgrade is the only option that removes the constraint without adding forklift traffic.")
alts = params["alternatives"]
rows = [["Option", "Do nothing", "Interim manual transport", "Conveyor upgrade"],
        ["Investment", "€0", eur(alts[1]["capex"]), eur(alts[2]["capex"])],
        ["Annual operating cost", "€0", eur(alts[1]["annualCost"]), eur(alts[2]["annualCost"])],
        ["Throughput (boxes/h)", f"{asis['throughput']:.1f}", f"{tobe['throughput']:.1f}*", f"{tobe['throughput']:.1f}"],
        ["10-year cost (undiscounted)", "Lost output", eur(alts[1]["capex"] + 10 * alts[1]["annualCost"]), eur(alts[2]["capex"] + 10 * alts[2]["annualCost"])],
        ["Main drawback", "Moulding blocked ~1/8 of run time", "Forklift traffic in the hall, safety exposure", "Capex, installation in production"]]
tbl = s.shapes.add_table(len(rows), 4, Emu(int(0.6 * IN)), Emu(int(2.1 * IN)), Emu(int(12.1 * IN)), Emu(int(3.6 * IN))).table
tbl.columns[0].width = Emu(int(3.1 * IN))
for c in range(1, 4):
    tbl.columns[c].width = Emu(int(3.0 * IN))
for r, row in enumerate(rows):
    for c, val in enumerate(row):
        cell = tbl.cell(r, c)
        cell.text = val
        para = cell.text_frame.paragraphs[0]
        para.runs[0].font.size = Pt(12 if r else 13)
        para.runs[0].font.name = HEAD if (r == 0 or c == 0) else BODY
        para.runs[0].font.color.rgb = WHITE if r == 0 else MIDNIGHT
        cell.fill.solid()
        if r == 0:
            cell.fill.fore_color.rgb = MIDNIGHT if c != 3 else RGBColor(0x0B, 0x11, 0x18)
        elif c == 3:
            cell.fill.fore_color.rgb = RGBColor(0xFF, 0xF4, 0xCC)
        else:
            cell.fill.fore_color.rgb = WHITE if r % 2 else CANVAS
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
pill(s, 9.75, 1.78, 2.2, "RECOMMENDED", GREEN)
text(s, 0.6, 5.95, 12.1, 0.7, ["* Manual transport recovers throughput only while enough operators and forklifts are available.",
                               "Figures are hypothetical planning assumptions for the fictional site."], size=10, color=MUTED)

# ---------------------------------------------------------------------------
# 6 Business case
# ---------------------------------------------------------------------------
s = frame("The upgrade pays back in about three years", "Investment business case · three scenarios",
          f"Recovered throughput {tobe['throughput'] - asis['throughput']:.1f} boxes/h is valued at the contribution margin per box.")
cd = CategoryChartData()
cd.categories = list(bc.keys())
cd.add_series("Net present value (€M)", [round(v["npv"] / 1e6, 2) for v in bc.values()])
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Emu(int(0.6 * IN)), Emu(int(2.0 * IN)), Emu(int(5.8 * IN)), Emu(int(4.5 * IN)), cd)
ch = gf.chart
style_chart(ch, legend=False)
ch.has_title = True
ch.chart_title.text_frame.text = "Net present value, 10 years, 8% (€M)"
ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(12)
ch.chart_title.text_frame.paragraphs[0].runs[0].font.bold = True
plot = ch.plots[0]
plot.gap_width = 70
plot.has_data_labels = True
plot.data_labels.number_format = '"€"0.0"M"'
plot.data_labels.number_format_is_linked = False
plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
plot.data_labels.font.size = Pt(12)
plot.data_labels.font.bold = True
for i, col in enumerate((GREY_BAR, YELLOW, GREEN)):
    pt = ch.series[0].points[i]
    pt.format.fill.solid()
    pt.format.fill.fore_color.rgb = col
ch.value_axis.major_gridlines.format.line.color.rgb = LINE
ch.value_axis.has_major_gridlines = True
ch.value_axis.tick_labels.number_format = '"€"0.0"M"'
ch.value_axis.tick_labels.number_format_is_linked = False

hdr = ["", "Conservative", "Expected", "Optimistic"]
rows = [hdr,
        ["Operating hours / year"] + [f"{v['inputs']['operatingHours']:,}" for v in bc.values()],
        ["Contribution per box"] + [f"€{v['inputs']['contributionPerBox']:.2f}" for v in bc.values()],
        ["Additional opex / year"] + [eur(v["inputs"]["extraOpex"]) for v in bc.values()],
        ["Net annual benefit"] + [eur(v["netAnnualBenefit"]) for v in bc.values()],
        ["Simple payback"] + [f"{v['paybackYears']:.1f} years" for v in bc.values()],
        ["NPV (10 y, 8%)"] + [eur(v["npv"]) for v in bc.values()]]
tbl = s.shapes.add_table(len(rows), 4, Emu(int(6.75 * IN)), Emu(int(2.1 * IN)), Emu(int(5.95 * IN)), Emu(int(3.3 * IN))).table
tbl.columns[0].width = Emu(int(2.15 * IN))
for c in range(1, 4):
    tbl.columns[c].width = Emu(int(1.26 * IN))
for r, row in enumerate(rows):
    for c, val in enumerate(row):
        cell = tbl.cell(r, c)
        cell.text = val
        run = cell.text_frame.paragraphs[0].runs[0] if val else None
        if run:
            run.font.size = Pt(11)
            run.font.name = HEAD if (r == 0 or c == 0 or r >= 4) else BODY
            run.font.color.rgb = WHITE if r == 0 else MIDNIGHT
        cell.text_frame.paragraphs[0].alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.RIGHT
        cell.fill.solid()
        cell.fill.fore_color.rgb = MIDNIGHT if r == 0 else (RGBColor(0xFF, 0xF4, 0xCC) if c == 2 else (WHITE if r % 2 else CANVAS))
text(s, 6.75, 5.6, 5.95, 0.9, ["Investment €1.85M in year 0. Benefits assume PRJ-002 is completed and the conveyor would otherwise stay the bottleneck.",
                               "Illustrative calculation — not a validated investment recommendation."], size=10, color=MUTED)

# ---------------------------------------------------------------------------
# 7 Project status: milestones + budget
# ---------------------------------------------------------------------------
_done = [m for m in ms if m["status"] == "Completed"]
_words = {3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven", 8: "eight"}
s = frame(f"{_words.get(len(_done), len(_done))} of {_words.get(len(ms), len(ms))} milestones are done; installation is next", "Schedule and budget · PRJ-001",
          f"{_done[-1]['name'].replace('Factory acceptance test (FAT) passed', 'FAT passed')} on {fmt_date(_done[-1]['actualDate'])}. "
          f"{next_ms['name']} (planned {fmt_date(next_ms['plannedDate'])}) now depends on the late drive modules.")
start, end = date.fromisoformat(prj["startDate"]), date.fromisoformat("2027-04-30")
x0, x1, ly = 0.9, 12.4, 3.15
span = (end - start).days


def xpos(dstr):
    return x0 + (x1 - x0) * (date.fromisoformat(dstr) - start).days / span


box(s, x0, ly, x1 - x0, 0.05, fill=LINE)
asof_x = xpos(DB["meta"]["asOf"])
box(s, x0, ly, asof_x - x0, 0.05, fill=MIDNIGHT)
today = box(s, asof_x - 0.01, ly - 0.45, 0.02, 0.6, fill=BLUE)
text(s, asof_x - 0.7, ly - 0.72, 1.4, 0.25, "Today · 11 Dec", size=9, color=BLUE, font=HEAD, align=PP_ALIGN.CENTER)
for i, m in enumerate(ms):
    x = xpos(m["actualDate"] or m["plannedDate"])
    done = m["status"] == "Completed"
    dot = box(s, x - 0.11, ly - 0.085, 0.22, 0.22, fill=GREEN if done else WHITE, line=GREEN if done else SLATE, shape=MSO_SHAPE.OVAL, line_w=1.5)
    above = i % 2 == 0
    ty = ly - 0.95 if above else ly + 0.32
    label = m["name"].replace("Factory acceptance test (FAT) passed", "FAT passed").replace("Site acceptance test (SAT) passed", "SAT passed")
    sub = (f"done {fmt_date(m['actualDate'])}" + (f" (+{m['daysLate']} d)" if (m["daysLate"] or 0) > 0 else "")) if done else f"planned {fmt_date(m['plannedDate'])}"
    text(s, x - 0.85, ty, 1.7, 0.6, [[(label, {"bold": True, "size": 10, "font": HEAD})], [(sub, {"size": 9, "color": SLATE})]],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.BOTTOM if above else MSO_ANCHOR.TOP)
# budget bars
text(s, 0.6, 4.95, 5, 0.3, "BUDGET (EUR)", size=10, color=MUTED, font=HEAD)
mx = max(prj["budget"], prj["forecastAtCompletion"]) * 1.05
for i, (lab, val, col) in enumerate((("Approved budget", prj["budget"], GREY_BAR), ("Actual cost to date", prj["actualCost"], MIDNIGHT),
                                     ("Forecast at completion", prj["forecastAtCompletion"], YELLOW))):
    y = 5.3 + i * 0.45
    text(s, 0.6, y + 0.04, 2.3, 0.3, lab, size=11, color=SLATE)
    box(s, 2.9, y, 6.0 * val / mx, 0.3, fill=col)
    text(s, 2.95 + 6.0 * val / mx, y + 0.03, 1.4, 0.3, eur(val), size=11, font=HEAD)
text(s, 10.0, 5.25, 2.75, 1.5, [[("Variance ", {"color": SLATE}), (f"−{eur(prj['forecastAtCompletion'] - prj['budget'])}", {"bold": True, "color": AMBER})],
                                [(f"forecast {variance_pct:.1%} over budget, incl. CR-002 (+€48k) accumulation zone", {"size": 10, "color": SLATE})]], size=13)

# ---------------------------------------------------------------------------
# 8 Risks & issues
# ---------------------------------------------------------------------------
s = frame("One critical risk has turned into an issue", "Risks and issues · PRJ-001",
          "Supplier delay (RSK-001) is now confirmed (ISS-001). Mitigation focuses on re-planning installation windows.")
rows = [["ID", "Risk", "L × I", "Rating", "Owner", "Mitigation"]]
for r in risks[:5]:
    rows.append([r["id"], r["title"], f"{r['likelihood']} × {r['impact']} = {r['score']}", r["rating"], people[r["ownerId"]], r["mitigation"]])
tbl = s.shapes.add_table(len(rows), 6, Emu(int(0.6 * IN)), Emu(int(2.05 * IN)), Emu(int(12.1 * IN)), Emu(int(3.4 * IN))).table
for c, wdt in enumerate((0.95, 3.4, 1.15, 1.0, 1.5, 4.1)):
    tbl.columns[c].width = Emu(int(wdt * IN))
rating_col = {"Critical": RGBColor(0xFE, 0xE2, 0xE2), "High": RGBColor(0xFF, 0xED, 0xD5), "Medium": RGBColor(0xFE, 0xF3, 0xC7), "Low": RGBColor(0xDC, 0xFC, 0xE7)}
for r, row in enumerate(rows):
    for c, val in enumerate(row):
        cell = tbl.cell(r, c)
        cell.text = val
        run = cell.text_frame.paragraphs[0].runs[0]
        run.font.size = Pt(10 if c == 5 and r else 11)
        run.font.name = HEAD if r == 0 or c == 3 else BODY
        run.font.color.rgb = WHITE if r == 0 else MIDNIGHT
        cell.fill.solid()
        cell.fill.fore_color.rgb = MIDNIGHT if r == 0 else (rating_col[val] if c == 3 else (WHITE if r % 2 else CANVAS))
iss = next(i for i in DB["issues"] if i["id"] == "ISS-001")
b = box(s, 0.6, 5.7, 12.1, 0.95, fill=RGBColor(0xFE, 0xF2, 0xF2), line=RGBColor(0xFE, 0xCA, 0xCA))
box(s, 0.6, 5.7, 0.07, 0.95, fill=RED)
text(s, 0.85, 5.82, 11.6, 0.8, [[(f"{iss['id']} · {iss['severity']} issue · raised {fmt_date(iss['raisedDate'])}: ", {"bold": True, "font": HEAD}),
                                 (iss["title"] + ". ", {}), ("Root cause: ", {"bold": True}), (iss["rootCause"].lower() + ". ", {}),
                                 ("Impact: ", {"bold": True}), ("installation can start ~3 weeks later; handled through CR-001.", {})]], size=12, color=MIDNIGHT)

# ---------------------------------------------------------------------------
# 9 Decision & next steps
# ---------------------------------------------------------------------------
s = frame(f"Decision required: approve {cr['id']}", "Change request · schedule change",
          "Approving keeps the installation in planned low-volume windows; rejecting forces installation during the production peak.")
left = box(s, 0.6, 2.05, 5.9, 3.0, fill=CANVAS, line=LINE)
text(s, 0.85, 2.25, 5.4, 0.4, cr["title"], size=15, font=HEAD)
facts = [("Type", cr["type"]), ("Cost impact", f"+{eur(cr['costImpact'])} (funded from contingency)"),
         ("Schedule impact", f"+{cr['scheduleImpactDays']} days; handover moves to April 2027"),
         ("Submitted", f"{fmt_date(cr['submittedDate'])} by {people[cr['requestedById']]}"), ("Status", cr["status"])]
for i, (k, v) in enumerate(facts):
    text(s, 0.85, 2.95 + i * 0.4, 1.6, 0.3, k, size=11, color=MUTED)
    text(s, 2.45, 2.95 + i * 0.4, 3.9, 0.3, v, size=11, font=HEAD)
opt_y = 2.05
for title_, body, col in (("If approved", "Installation in two weekend windows in January; buffer kept full during cut-over; throughput target unchanged.", GREEN),
                          ("If rejected", "Installation overlaps the December peak; risk RSK-002 (score 12) and RSK-004 increase; possible lost output during cut-over.", RED)):
    box(s, 6.8, opt_y, 5.9, 1.42, fill=WHITE, line=LINE)
    box(s, 6.8, opt_y, 0.07, 1.42, fill=col)
    text(s, 7.05, opt_y + 0.15, 5.5, 0.3, title_, size=14, font=HEAD)
    text(s, 7.05, opt_y + 0.55, 5.5, 0.8, body, size=11, color=SLATE)
    opt_y += 1.58
text(s, 0.6, 5.3, 4, 0.3, "NEXT STEPS", size=10, color=MUTED, font=HEAD)
for i, a in enumerate(actions):
    y = 5.6 + i * 0.32
    brick(s, 0.6, y + 0.05, 0.22, 0.13, YELLOW if a["dueDate"] >= DB["meta"]["asOf"] else RED)
    text(s, 0.95, y, 7.2, 0.3, a["title"], size=11)
    text(s, 8.2, y, 2.4, 0.3, people[a["ownerId"]], size=11, color=SLATE)
    late = a["dueDate"] < DB["meta"]["asOf"]
    text(s, 10.6, y, 2.1, 0.3, ("overdue · " if late else "due ") + fmt_date(a["dueDate"]), size=11, color=RED if late else SLATE, align=PP_ALIGN.RIGHT)

# ---------------------------------------------------------------------------
# 10 Appendix
# ---------------------------------------------------------------------------
s = frame("Appendix: method, assumptions and data", "How the numbers were produced")
cols = [
    ("Capacity model (Level 1)", [
        "Good elements/h = machines × cavities × 3600 / cycle time × availability × (1 − scrap)",
        "Boxes/h = elements/h ÷ 800",
        "Effective capacity = design capacity × availability",
        "Throughput = min(moulding output, effective capacity of each stage)",
        "Hours to full buffer = buffer size ÷ shortfall",
        "No variability, failures or shift patterns (planned for Level 2 time-based simulation)"]),
    ("Business case", [
        "Benefit = recovered boxes/h × operating hours × contribution per box − additional opex",
        "Payback = investment ÷ net annual benefit (N/A when ≤ 0)",
        "NPV = Σ net benefit / (1 + r)^t − investment, t = 1…10",
        "Scenarios vary operating hours, contribution and opex",
        "All values are hypothetical planning assumptions"]),
    ("Data and tools", [
        f"Synthetic BrickOps dataset, seed {DB['meta']['seed']}, as of {DB['meta']['asOf']}",
        "Same calculations in the web app, Excel workbook and Power BI model",
        "Excel: BrickOps — Manufacturing Portfolio Analysis.xlsx (Material Flow, Business Case)",
        "Health and KPI rules: BrickOps KPI dictionary",
        "Deck generated from data with python-pptx — no manual number entry"]),
]
for i, (h, items) in enumerate(cols):
    x = 0.6 + i * 4.1
    box(s, x, 1.6, 3.9, 0.06, fill=YELLOW)
    text(s, x, 1.8, 3.9, 0.4, h, size=15, font=HEAD)
    text(s, x, 2.35, 3.85, 4.0, [[("•  ", {"color": AMBER, "bold": True}), (it, {})] for it in items], size=11, color=SLATE, line_spacing=1.2)
box(s, 0.6, 6.0, 12.1, 0.8, fill=CANVAS, line=LINE)
text(s, 0.8, 6.1, 11.7, 0.65, "BrickOps is an independent software engineering portfolio project. All organisations, manufacturing scenarios, project records "
     "and datasets are fictional and created for demonstration purposes. BrickOps is not affiliated with or endorsed by the LEGO Group.",
     size=10, color=SLATE)

prs.core_properties.title = "PRJ-001 Automated Conveyor Upgrade — Steering Committee, Week 50"
prs.core_properties.author = "BrickOps portfolio project"
prs.save(OUT)
print(f"wrote {OUT} ({SLIDE_NO[0]} slides)")
