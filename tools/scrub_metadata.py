"""Remove personal metadata that Office adds when it saves a file (user name, local folder path).

    .venv/Scripts/python tools/scrub_metadata.py [file ...]

Without arguments it cleans the workbook, the deck and the governance documents in place.
Office writes the signed-in user into lastModifiedBy, Scenario Manager scenarios and pivot caches,
and the local folder into the workbook. None of that belongs in a published file.
"""

from __future__ import annotations

import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUTHOR = "BrickOps portfolio project"
DEFAULT_FILES = [
    ROOT / "analytics" / "excel" / "BrickOps - Manufacturing Portfolio Analysis.xlsx",
    ROOT / "presentations" / "BrickOps - PRJ-001 Steering Committee (Week 50).pptx",
    *sorted((ROOT / "governance").glob("*.docx")),
]

RULES: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"<dc:creator>[^<]*</dc:creator>"), f"<dc:creator>{AUTHOR}</dc:creator>"),
    (re.compile(r"<cp:lastModifiedBy>[^<]*</cp:lastModifiedBy>"), f"<cp:lastModifiedBy>{AUTHOR}</cp:lastModifiedBy>"),
    # workbook.xml: the folder the file was last saved in
    (re.compile(r'<mc:AlternateContent[^>]*><mc:Choice Requires="x15"><x15ac:absPath [^>]*/></mc:Choice></mc:AlternateContent>'), ""),
    # Scenario Manager and pivot caches record the Windows user
    (re.compile(r'(<scenario [^>]*?\buser=")[^"]*(")'), rf"\g<1>{AUTHOR}\g<2>"),
    (re.compile(r'(\brefreshedBy=")[^"]*(")'), rf"\g<1>{AUTHOR}\g<2>"),
]


def scrub(path: Path) -> int:
    changed = 0
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / path.name
        with zipfile.ZipFile(path) as zin, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                if item.filename.endswith(".xml") and not data.startswith((b"\xff\xfe", b"\xfe\xff")):  # skip UTF-16 parts
                    text = data.decode("utf-8")
                    new = text
                    for pattern, repl in RULES:
                        new = pattern.sub(repl, new)
                    if new != text:
                        changed += 1
                        data = new.encode("utf-8")
                zout.writestr(item, data)
        shutil.copy2(out, path)
    return changed


if __name__ == "__main__":
    files = [Path(a) for a in sys.argv[1:]] or DEFAULT_FILES
    for f in files:
        print(f"{f.name}: {scrub(f)} part(s) cleaned")
