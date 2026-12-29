"""Figures for the explorer, each read from a saved file, and the checks that keep them honest.

`figures.toml` says where each figure lives and what it should read. The app shows the stored value, never the typed
one, and `problems()` lists every figure where the two differ. Standard library only.
"""

from __future__ import annotations

import hashlib
import json
import tomllib
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SETUP = tomllib.loads((ROOT / "explorer" / "figures.toml").read_text(encoding="utf-8"))
GROUPS: dict[str, str] = SETUP["groups"]
LABELS = ("measured", "projection", "judgement", "simulated", "record")


@dataclass(frozen=True)
class Figure:
    id: str
    group: str
    label: str
    file: str
    fields: list[str]
    expect: str
    show: str = "{}"
    fmt: str = "plain"
    note: str = ""


@cache
def data(name: str) -> Any:
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def report(name: str) -> Any:
    return data(f"reports/{name}.json")


def load() -> list[Figure]:
    return [Figure(**x) for x in SETUP["figure"]]


def render(value: Any, fmt: str) -> str:
    if value is None:
        return "not measured yet"
    if fmt == "usd":
        return f"${value:,.0f}"
    if fmt == "cents":
        return f"${value:,.2f}"
    if fmt == "seconds":
        return f"{value:.2f} s"
    return f"{value:,}" if isinstance(value, int | float) else str(value)


def stored(file: str, field: str) -> Any:
    """`a/0/b` walks through objects and lists."""
    node = data(file)
    for part in field.split("/"):
        node = node[int(part)] if isinstance(node, list) else node[part]
    return node


def value(f: Figure) -> str:
    return f.show.format(*(render(stored(f.file, x), f.fmt) for x in f.fields))


def basis(f: Figure) -> str:
    """How the figure came about, as the saved file labels it. The label nearest to the figure wins."""
    node, found = data(f.file), ""
    for part in [None, *f.fields[0].split("/")]:
        if part is not None:
            node = node[int(part)] if isinstance(node, list) else node[part]
        if isinstance(node, dict):
            found = node.get("label", found)
    return found


def problems(figures: list[Figure] | None = None) -> list[str]:
    found, seen = [], set()
    for f in load() if figures is None else figures:
        if f.id in seen:
            found.append(f"{f.id}: duplicate id")
        seen.add(f.id)
        if f.group not in GROUPS:
            found.append(f"{f.id}: unknown group {f.group}")
        try:
            got = value(f)
        except (OSError, KeyError, IndexError, TypeError, ValueError) as exc:
            found.append(f"{f.id}: cannot read {f.fields} from {f.file} ({type(exc).__name__})")
            continue
        if got != f.expect:
            found.append(f"{f.id}: {f.file} says {got!r}, figures.toml expects {f.expect!r}")
        if not basis(f).startswith(LABELS):
            found.append(f"{f.id}: {f.file} does not say how the figure came about")
    return found


def changed_sources() -> list[str]:
    """Copied source files whose hash is not the one written down when they were copied."""
    out = []
    for x in data("source/SOURCES.json")["files"]:
        raw = (ROOT / x["file"]).read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(raw).hexdigest() != x["sha256"]:
            out.append(x["file"])
    return out


def search(figures: list[Figure], text: str) -> list[Figure]:
    needle = text.strip().lower()
    return [f for f in figures if needle in f"{f.id} {f.label} {value(f)} {f.note} {f.file}".lower()]
