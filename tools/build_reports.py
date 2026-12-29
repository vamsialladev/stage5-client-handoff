"""Make reports/*.json from the copied handoff documents and records.   python -m tools.build_reports

Nothing is added: each value is a cell of a source table, a count of records, or a field of a saved run.
"""

from __future__ import annotations

import json
import re
import tomllib
from collections import Counter
from typing import Any

from tools import parse

CHECKS = "measured: the daily check of the two real demo apps, from GitHub's own logs"
RUNS = "measured: Claude Haiku 5.5 on synthetic cases, 3 runs each"
RECORD = "record: the handoff documents, for a simulated client"
APPS = {"hotel-ops-assistant": "Policy assistant", "guest-request-agent": "Email agent"}
SAVED = {"hotel-ops-assistant": "p1-v1.6.0-2026-10-15", "guest-request-agent": "p2-v1.1.0-2026-10-15"}
MIN_REQUESTS = 5  # below this, the check does not judge the error rate


def health() -> dict[str, Any]:
    checks = json.loads(parse.text("health-history.json"))["checks"]
    answers = [(app, x) for c in checks for app, x in c["apps"].items()]
    states = Counter(x["state"] for _, x in answers)
    counted = [x for _, x in answers if x["requests_24h"] is not None]
    return {
        "label": CHECKS,
        "first_day": checks[0]["at"][:10],
        "last_day": checks[-1]["at"][:10],
        "checks": len(checks),
        "on_schedule": sum(c["event"] == "schedule" for c in checks),
        "answers": len(answers),
        "states": {s: states.get(s, 0) for s in ("up", "asleep", "starting", "down")},
        "error_rate_judged": sum(x["requests_24h"] >= MIN_REQUESTS for x in counted),
        "error_rate_answers": len(counted),
        "min_requests": MIN_REQUESTS,
        "days": [
            {
                "at": c["at"].replace("T", " ").rstrip("Z"),
                "event": c["event"],
                **{APPS[a]: x for a, x in c["apps"].items()},
            }
            for c in checks
        ],
    }


def levels() -> dict[str, Any]:
    (rows,) = parse.tables(parse.section(parse.text("SLOS.md"), "## Service levels"))
    gates = tomllib.loads(parse.text("gates.toml"))
    measured = {}
    for app, name in SAVED.items():
        dev = json.loads(parse.text(f"{name}.json"))["splits"]["dev"]
        got = {"p95_s": dev["latency"]["p95_s"], "cost_per_1000": dev["cost_per_1000"]}
        limits = gates[app]["budgets"]
        measured[app] = {
            "name": APPS[app],
            "run": name,
            "got": got,
            "limits": limits,
            "met": all(got[k] <= limits[k] for k in got),
        }
    return {"label": RUNS, "targets": rows, "measured": measured}


def checklist() -> dict[str, Any]:
    doc = parse.text("HANDOFF_CHECKLIST.md")
    items = []
    for heading in re.findall(r"^## .+$", doc, re.M):
        body = re.sub(r"\n  +", " ", parse.section(doc, heading))
        for mark, words in re.findall(r"^- \[([ x])\] (.+)$", body, re.M):
            # The links to the evidence stay in the source file. The part already says which items are the owner's.
            words = re.sub(r" — (\[[^\]]+\]\([^)]+\)(, )?)+$", "", words.removeprefix("**owner** "))
            items.append({"part": heading[3:], "item": parse.plain(words), "done": mark == "x"})
    return {
        "label": RECORD,
        "status_date": re.search(r"Status as of (\d{4}-\d\d-\d\d)", doc)[1],
        "total": len(items),
        "done": sum(i["done"] for i in items),
        "items": items,
    }


def demo_check() -> dict[str, Any]:
    (apps,) = parse.tables(parse.text("demo-check-report.md"))
    (read,) = parse.tables(parse.text("demo-check-CHECKED.md"))
    if [a["Stage"] for a in apps] != [r["Stage"] for r in read]:
        raise ValueError("the two demo-check files do not list the same apps")
    return {
        "label": "measured: one question to each live app, asked in a browser on 2026-12-27",
        "asked": len(apps),
        "answered": sum(a["Result"] == "works" for a in apps),
        "apps": [{**a, **{k: v for k, v in r.items() if k != "Stage"}} for a, r in zip(apps, read, strict=True)],
    }


def runbooks() -> dict[str, Any]:
    doc = parse.text("RUNBOOKS.md")
    books = []
    for heading in re.findall(r"^## \d\. .+$", doc, re.M):
        body = parse.section(doc, heading)

        def part(name: str, body: str = body) -> str:
            found = re.search(rf"\*\*{name}:\*\* (.+?)(?=\n\n|\Z)", body, re.S)
            return parse.plain(" ".join(found[1].split())) if found else ""

        books.append(
            {
                "name": heading.split(". ", 1)[1],
                "notice": part("You notice"),
                "steps": len(re.findall(r"^\d+\. ", body, re.M)),
                "check": part("Check it worked"),
            }
        )
    return {"label": RECORD, "count": len(books), "books": books}


def build() -> dict[str, Any]:
    return {
        "health": health(),
        "levels": levels(),
        "checklist": checklist(),
        "demo_check": demo_check(),
        "runbooks": runbooks(),
    }


if __name__ == "__main__":
    parse.dump(build(), parse.ROOT / "reports")
