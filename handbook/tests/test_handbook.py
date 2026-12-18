"""Tests for the code that converts and generates handbook pages."""

import copy
import re
import sys
from pathlib import Path

import pytest

HANDBOOK = Path(__file__).resolve().parents[1]
ROOT = HANDBOOK.parent
sys.path.insert(0, str(HANDBOOK))

import publish  # noqa: E402
import reference  # noqa: E402


@pytest.fixture(scope="module")
def loaded():
    return reference.load(ROOT)


@pytest.fixture
def model(loaded):
    return copy.deepcopy(loaded)


# Publishing repository Markdown


def test_list_gets_a_blank_line_before_it():
    assert publish.to_python_markdown("Rules:\n1. One\n2. Two") == "Rules:\n\n1. One\n2. Two\n"


def test_code_is_left_alone():
    text = "```\nRules:\n* one\n[a](b.md)\n```\n"
    assert publish.publish(text, "governance/README.md") == text


def test_content_nested_in_a_numbered_list_is_indented_by_four():
    text = "1. Run:\n   ```powershell\n   go\n   ```\n2. Next"
    assert publish.to_python_markdown(text) == "1. Run:\n    ```powershell\n    go\n    ```\n2. Next\n"


def test_diagram_nodes_are_tinted_so_they_work_in_dark_mode():
    text = "```mermaid\n    style C fill:#FEE2E2,stroke:#DC2626\n```"
    assert "style C fill:#DC2626,fill-opacity:0.15,stroke:#DC2626" in publish.publish(text, "governance/PROCESS_MAPS.md")


@pytest.mark.parametrize("link, expected", [
    ("[a](RACI.md)", "[a](../prj-001/raci.md)"),
    ("[a](../docs/KPI_DICTIONARY.md#measures)", "[a](../reference/kpi-dictionary.md#measures)"),
    ("[a](My%20Report.docx)", f"[a]({publish.REPO}/blob/main/governance/My%20Report.docx)"),
    ("[a](https://example.com/x.md)", "[a](https://example.com/x.md)"),
    ("![a](../docs/images/x.png)", "![a](../assets/x.png)"),
])
def test_links(link, expected):
    assert publish.rewrite_links(link, "governance/README.md").strip() == expected


def test_every_published_file_exists():
    assert [p for p in publish.PUBLISHED if not (ROOT / p).is_file()] == []


# Generated reference


def test_sources_agree(model):
    assert reference.check(model) == []


def test_parse_dax_separates_measures_columns_and_tables():
    dax = 'CALCULATE ( [Open Risks], FactRisk[Rating] = "Critical [High]", ALL ( DimDate ) )'
    assert reference.parse_dax(dax, {"FactRisk", "DimDate"}) == (["Open Risks"], [("FactRisk", "Rating")], ["DimDate"])


def test_every_measure_is_on_exactly_one_page(model):
    text = "\n".join(md for path, (md, _) in reference.pages(model).items() if "/measures/" in path)
    for measure in model.measures.values():
        assert text.count(f"{{ #{measure.anchor} }}") == 1, measure.name


def test_lineage(model):
    assert "Budget Variance %" in model.used_by("Budget Variance")
    assert {v.page for v in model.shown_on("Blocked Hours")} == {"equipment"}


def test_check_reports_a_changed_definition(model):
    model.measures["Open Risks"].description = "Something else."
    assert reference.check(model) == ["measure [Open Risks] is described differently in docs/KPI_DICTIONARY.md"]


def test_check_reports_a_removed_column(model):
    table = model.tables["FactRisk"]
    table["columns"] = [c for c in table["columns"] if c["name"] != "Rating"]
    problems = "\n".join(reference.check(model))
    assert "[Open Critical Risks] uses unknown column FactRisk[Rating]" in problems
    assert "FactRisk.csv columns differ" in problems


def test_risk_matrix_uses_the_bands_from_calc(model):
    matrix = reference.values(model, ROOT)["risk_matrix"]
    assert len(re.findall(r'class="rating', matrix)) == 25
    assert matrix.count("critical") == 3  # 4x5, 5x4 and 5x5
