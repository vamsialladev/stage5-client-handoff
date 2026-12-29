"""Every figure matches its saved file, every saved file can be rebuilt, and the page opens and only reads."""

from __future__ import annotations

import dataclasses
import re
from pathlib import Path

import pytest

from explorer import figures as fx
from tools import build_reports, parse

APP = str(fx.ROOT / "explorer" / "streamlit_app.py")


def test_every_figure_reads_what_is_published():
    assert fx.problems() == []


def test_the_source_files_are_unchanged_copies():
    assert fx.changed_sources() == []
    listed = {x["file"] for x in fx.data("source/SOURCES.json")["files"]}
    there = {p.relative_to(fx.ROOT).as_posix() for p in (fx.ROOT / "source").rglob("*") if p.is_file()}
    assert {p for p in there if "__pycache__" not in p} == listed | {"source/SOURCES.json"}


def test_the_reports_are_what_the_source_files_give(tmp_path: Path):
    parse.dump(build_reports.build(), tmp_path)
    made = {p.name: p.read_text(encoding="utf-8") for p in tmp_path.iterdir()}
    kept = {p.name: p.read_text(encoding="utf-8") for p in (fx.ROOT / "reports").iterdir()}
    assert made == kept


def test_a_wrong_figure_is_caught():
    good = fx.load()[0]
    assert any("expects 'wrong'" in p for p in fx.problems([dataclasses.replace(good, expect="wrong")]))
    assert any("cannot read" in p for p in fx.problems([dataclasses.replace(good, fields=["none/such"])]))


def test_the_explorer_only_reads():
    for name in ("streamlit_app.py", "parts.py", "figures.py"):
        code = (fx.ROOT / "explorer" / name).read_text(encoding="utf-8")
        assert not re.search(r"write_|open\(|\brequests\.|urllib|sqlite|environ|secrets|subprocess|anthropic", code), (
            name
        )


@pytest.fixture
def page():
    testing = pytest.importorskip("streamlit.testing.v1")
    at = testing.AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception
    return at


def test_every_tab_opens_and_the_page_says_what_it_is(page):
    assert len(page.tabs) == len(fx.SETUP["tabs"])
    assert "synthetic" in page.info[0].value or "simulated" in page.info[0].value


def test_the_search_finds_and_finds_nothing(page):
    page.text_input(key="search").set_value("no such figure").run()
    assert not page.exception
    assert any(c.value.startswith("Showing 0 of") for c in page.caption)


def test_dollar_signs_never_turn_into_formulas(page):
    for x in (*page.markdown, *page.warning, *page.info):
        assert "$" not in x.value.replace("\\$", ""), x.value[:80]
