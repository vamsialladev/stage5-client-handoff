"""Small helpers for build_reports.py: read Markdown tables, write JSON the same way every time."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "source"


def text(name: str) -> str:
    return (SOURCE / name).read_text(encoding="utf-8")


def plain(cell: str) -> str:
    """Markdown to plain words: links keep their text, bold and code marks go."""
    cell = re.sub(r"<(https?://[^>]+)>", r"\1", cell)
    cell = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cell)
    return cell.replace("**", "").replace("`", "").replace("*", "").strip()


def section(doc: str, heading: str) -> str:
    """The text under one heading, up to the next heading of the same or a higher level."""
    lines = doc.splitlines()
    start = lines.index(heading)
    level = len(heading) - len(heading.lstrip("#"))
    out = []
    for line in lines[start + 1 :]:
        if re.match(rf"#{{1,{level}}} ", line):
            break
        out.append(line)
    return "\n".join(out)


def tables(doc: str) -> list[list[dict[str, str]]]:
    found, block = [], []
    for line in [*doc.splitlines(), ""]:
        if line.startswith("|"):
            block.append([plain(c) for c in line.strip().strip("|").split("|")])
        elif block:
            head, _, *body = block
            found.append([dict(zip(head, row, strict=True)) for row in body])
            block = []
    return found


def dump(reports: dict[str, Any], out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    for name, content in reports.items():
        body = json.dumps(content, indent=1, ensure_ascii=False) + "\n"
        (out / f"{name}.json").write_text(body, encoding="utf-8", newline="\n")
