"""MkDocs hooks: add the published and generated pages to the site and fill in {{ values }}."""

from __future__ import annotations

import logging
import re
import sys
from pathlib import Path

from mkdocs.structure.files import File

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import publish  # noqa: E402
import reference  # noqa: E402

log = logging.getLogger("mkdocs.hooks.handbook")
state: dict = {}


def on_files(files, config):
    model = reference.load(ROOT)
    state["values"] = reference.values(model, ROOT)
    for problem in reference.check(model):
        log.warning("Sources disagree: %s", problem)  # fails the build with --strict

    by_hand = {f.src_uri for f in files}
    for f in files.documentation_pages():
        f.edit_uri = f"handbook/pages/{f.src_uri}"

    def add(path: str, source: str, **content):
        if path in by_hand:
            log.warning("%s is both written by hand and generated from %s", path, source)
        page = File.generated(config, path, **content)
        page.edit_uri = source
        files.append(page)

    for path, (markdown, source) in reference.pages(model).items():
        add(path, source, content=markdown)

    pictures = {f"docs/images/{p.name}" for p in (ROOT / "docs" / "images").glob("powerbi-*.png")}
    for source, path in publish.PUBLISHED.items():
        text = (ROOT / source).read_text(encoding="utf-8")
        pictures.update(publish.images(text, source))
        add(path, source, content=publish.publish(text, source))
    for picture in sorted(pictures):
        add(publish.asset_path(picture), picture, abs_src_path=str(ROOT / picture))
    return files


def on_page_markdown(markdown, page, **_):
    if page.file.edit_uri != f"handbook/pages/{page.file.src_uri}":
        return markdown  # published documents keep their own {{placeholders}}

    def fill(match: re.Match) -> str:
        if match[1] not in state["values"]:
            log.warning("%s: unknown value {{ %s }}", page.file.src_uri, match[1])
            return match[0]
        return state["values"][match[1]]

    return re.sub(r"\{\{ (\w+) \}\}", fill, markdown)
