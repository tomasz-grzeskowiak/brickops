"""Export the weekly status report (Word) and the steering committee deck (PowerPoint) to PDF.

    .venv/Scripts/python tools/export_pdfs.py

Needs Windows with desktop Word and PowerPoint.
"""

from __future__ import annotations

from pathlib import Path

import pythoncom
import win32com.client as win32

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "governance" / "PRJ-001 Weekly Status Report - 2026-W50.docx"
DECK = ROOT / "presentations" / "BrickOps - PRJ-001 Steering Committee (Week 50).pptx"

WD_EXPORT_PDF = 17
PP_SAVE_AS_PDF = 32


def export_report() -> None:
    word = win32.DispatchEx("Word.Application")
    word.Visible = False
    try:
        doc = word.Documents.Open(str(REPORT), ReadOnly=True)
        doc.ExportAsFixedFormat(str(REPORT.with_suffix(".pdf")), WD_EXPORT_PDF)
        doc.Close(False)
        print("wrote", REPORT.with_suffix(".pdf").name)
    finally:
        word.Quit()


def export_deck() -> None:
    pp = win32.DispatchEx("PowerPoint.Application")
    try:
        pres = pp.Presentations.Open(str(DECK), True, False, False)
        pres.SaveAs(str(DECK.with_suffix(".pdf")), PP_SAVE_AS_PDF)
        pres.Close()
        print("wrote", DECK.with_suffix(".pdf").name)
    finally:
        pp.Quit()


if __name__ == "__main__":
    pythoncom.CoInitialize()
    export_report()
    export_deck()
