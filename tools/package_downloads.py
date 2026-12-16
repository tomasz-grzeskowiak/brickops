"""Copy the finished deliverables into the web app (web/public) and render preview images.

    .venv/Scripts/python tools/package_downloads.py [--no-render]

Renders slide and worksheet previews with PowerPoint and Excel (Windows with Office only).
--no-render copies the files and builds the Power BI zip without rendering.
"""

from __future__ import annotations

import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUB = ROOT / "web" / "public"
DL = PUB / "downloads"
IMG = PUB / "images"

FILES = {
    "analytics/excel/BrickOps - Manufacturing Portfolio Analysis.xlsx": "BrickOps-Manufacturing-Portfolio-Analysis.xlsx",
    "presentations/BrickOps - PRJ-001 Steering Committee (Week 50).pptx": "BrickOps-PRJ-001-Steering-Committee-W50.pptx",
    "presentations/BrickOps - PRJ-001 Steering Committee (Week 50).pdf": "BrickOps-PRJ-001-Steering-Committee-W50.pdf",
    "governance/PRJ-001 Weekly Status Report - 2026-W50.docx": "BrickOps-PRJ-001-Weekly-Status-Report-2026-W50.docx",
    "governance/PRJ-001 Weekly Status Report - 2026-W50.pdf": "BrickOps-PRJ-001-Weekly-Status-Report-2026-W50.pdf",
    "governance/Weekly Status Report - Template.docx": "BrickOps-Weekly-Status-Report-Template.docx",
}
EXCEL_SHEETS = ["Dashboard", "Material Flow", "Business Case", "Risk Matrix", "Cost Analysis"]


def copy_files() -> None:
    from scrub_metadata import DEFAULT_FILES, scrub

    for f in DEFAULT_FILES:  # never ship the Office user name or local paths
        scrub(f)
    DL.mkdir(parents=True, exist_ok=True)
    for src, dst in FILES.items():
        shutil.copy2(ROOT / src, DL / dst)
        print("copied", dst)
    for png in (ROOT / "docs" / "images").glob("powerbi-*.png"):
        (IMG / "powerbi").mkdir(parents=True, exist_ok=True)
        shutil.copy2(png, IMG / "powerbi" / png.name)


def powerbi_zip() -> None:
    out = DL / "BrickOps-PowerBI.zip"
    base = ROOT / "analytics" / "power-bi"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(base.rglob("*")):
            if not p.is_file() or ".pbi" in p.parts or "__pycache__" in p.parts:
                continue
            arc = Path("BrickOps-PowerBI") / p.relative_to(base)
            if p.name == "model.bim":
                # point the DataFolder parameter at the unzipped folder (C:\BrickOps-PowerBI\data)
                text = p.read_text(encoding="utf-8").replace("C:\\\\BrickOps\\\\analytics\\\\power-bi\\\\data", "C:\\\\BrickOps-PowerBI\\\\data")
                assert "BrickOps-PowerBI" in text, "DataFolder placeholder not found in model.bim"
                z.writestr(str(arc), text)
            else:
                z.write(p, arc)
    print("zipped", out.name, f"{out.stat().st_size / 1024:.0f} KB")


def to_webp(folder: Path, max_width: int = 1800) -> None:
    """Shrink PNG previews to WebP for the web app."""
    from PIL import Image

    for png in folder.glob("*.png"):
        im = Image.open(png).convert("RGB")
        if im.width > max_width:
            im = im.resize((max_width, round(im.height * max_width / im.width)), Image.LANCZOS)
        im.save(png.with_suffix(".webp"), "WEBP", quality=86, method=6)
        png.unlink()


def render_slides() -> None:
    import pythoncom
    import win32com.client as win32

    target = IMG / "deck"
    target.mkdir(parents=True, exist_ok=True)
    pythoncom.CoInitialize()
    pp = win32.DispatchEx("PowerPoint.Application")
    pres = pp.Presentations.Open(str(ROOT / "presentations" / "BrickOps - PRJ-001 Steering Committee (Week 50).pptx"), True, False, False)
    try:
        for i in range(1, pres.Slides.Count + 1):
            pres.Slides(i).Export(str(target / f"slide-{i:02d}.png"), "PNG", 1280, 720)
        print("rendered", pres.Slides.Count, "slides")
    finally:
        pres.Close()
        pp.Quit()


def render_excel() -> None:
    import pythoncom
    import win32com.client as win32

    target = IMG / "excel"
    target.mkdir(parents=True, exist_ok=True)
    pythoncom.CoInitialize()
    xl = win32.DispatchEx("Excel.Application")
    xl.Visible = False
    xl.DisplayAlerts = False
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "wb.xlsx"
        shutil.copy2(ROOT / "analytics" / "excel" / "BrickOps - Manufacturing Portfolio Analysis.xlsx", copy)
        wb = xl.Workbooks.Open(str(copy))
        try:
            for name in EXCEL_SHEETS:
                ws = wb.Worksheets(name)
                ws.Activate()
                xl.ActiveWindow.DisplayGridlines = False
                rng = ws.UsedRange
                # include charts and slicers that sit outside the used range
                last_row, last_col = rng.Row + rng.Rows.Count - 1, rng.Column + rng.Columns.Count - 1
                for shp in ws.Shapes:
                    last_row = max(last_row, shp.BottomRightCell.Row)
                    last_col = max(last_col, shp.BottomRightCell.Column)
                if name == "Dashboard":
                    last_col = min(last_col, 18)  # chart helper data starts in column S
                area = ws.Range(ws.Cells(1, 1), ws.Cells(last_row, last_col))
                area.CopyPicture(1, 2)
                co = ws.ChartObjects().Add(0, 0, area.Width, area.Height)
                co.Chart.ChartArea.Format.Line.Visible = 0
                co.Activate()
                co.Chart.Paste()
                png = target / f"{name.lower().replace(' ', '-')}.png"
                co.Chart.Export(str(png), "PNG")
                co.Delete()
                print("rendered sheet", name)
        finally:
            wb.Close(False)
            xl.Quit()


if __name__ == "__main__":
    copy_files()
    powerbi_zip()
    if "--no-render" not in sys.argv:
        render_slides()
        render_excel()
    for sub in ("deck", "excel", "powerbi"):
        if (IMG / sub).exists():
            to_webp(IMG / sub)
