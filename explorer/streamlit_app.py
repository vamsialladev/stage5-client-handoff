"""Handoff Results Explorer: the saved records of Stage 5, read-only.

It reads committed files in `reports/`. It calls no AI model, needs no key and saves nothing. Run it:

    python -m pip install -r explorer/requirements.txt
    python -m streamlit run explorer/streamlit_app.py

Simulated client, synthetic data. The two checked apps are real public demos.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from explorer import figures as fx  # noqa: E402
from explorer.parts import evidence_tab, footer, headline, md, rows, table  # noqa: E402


def ready_tab(figures: list[fx.Figure]) -> None:
    c = fx.report("checklist")
    still = [i for i in c["items"] if not i["done"]]
    st.warning(
        f"**Almost ready, not finished.** {c['done']} of {c['total']} items are done. The {len(still)} open ones need the owner's own "
        f"accounts, so the builder could not tick them. The list's date is {c['status_date']}."
    )
    headline(figures, "top")
    st.subheader("Still open")
    st.markdown(md("\n".join(f"- {i['item']}" for i in still)))
    st.subheader("Done")
    table([{"Part": i["part"], "Item": i["item"]} for i in c["items"] if i["done"]])
    st.caption("No real client team took over these systems. The handover is simulated.")


def up_tab(figures: list[fx.Figure]) -> None:
    h = fx.report("health")
    st.markdown(
        f"A daily job looks at the two real demo apps. These are all its results from {h['first_day']} to {h['last_day']}."
    )
    rows(figures, "health")
    only = st.toggle("Only the checks where an app was not up", key="notup")
    names = ("Policy assistant", "Email agent")
    shown = [d for d in reversed(h["days"]) if not only or any(d[n]["state"] != "up" for n in names)]
    st.caption(f"Showing {len(shown)} of {h['checks']} checks. Times are UTC.")
    st.dataframe(
        [
            {
                "Checked": d["at"],
                **{n: d[n]["state"] for n in names},
                "Requests in 24 hours": "not read"
                if d[names[0]]["requests_24h"] is None
                else str(sum(d[n]["requests_24h"] for n in names)),
                "Started by": "schedule" if d["event"] == "schedule" else "hand",
            }
            for d in shown
        ],
        hide_index=True,
        width="stretch",
    )
    st.caption("The alarm for an app that is down never had to fire. It is tested with recorded answers only.")


def levels_tab(figures: list[fx.Figure]) -> None:
    st.markdown(
        "Speed and cost come from the release test on synthetic questions, on October 15, 2026. They are not from real visitors."
    )
    rows(figures, "levels")
    st.subheader("What was promised, and who hears about it")
    column = {"Policy assistant": "Assistant (Project 1)", "Email agent": "Agent (Project 2)"}
    app = st.radio("App", list(column), horizontal=True, key="app")
    first = column["Policy assistant"]
    table(
        [
            {
                "Goal": r["Objective"],
                "Promise": r[first] if r[column[app]] == "same" else r[column[app]],
                "Alarm": r["Alerted by"],
            }
            for r in fx.report("levels")["targets"]
        ]
    )


def demo_tab(figures: list[fx.Figure]) -> None:
    rows(figures, "demo")
    d = fx.report("demo_check")
    st.markdown(
        f"**{d['answered']} of {d['asked']} apps answered.** An answer is not always a complete answer, so each one was read too."
    )
    table(
        [
            {
                "Stage": a["Stage"],
                "Question": a["Question"],
                "What it said": a["What the app said"],
                "Verdict": a["Verdict"],
                "Seconds": a["Seconds"],
            }
            for a in d["apps"]
        ]
    )
    st.caption(
        "The AI coding assistant (Claude Code) read the answers, not an outside person. One question shows that an app works. "
        "It does not show how good its answers are."
    )


def books_tab(figures: list[fx.Figure]) -> None:
    rows(figures, "books")
    books = {b["name"]: b for b in fx.report("runbooks")["books"]}
    b = books[st.selectbox("What happened?", list(books), key="book")]
    if b["notice"]:  # planned work, such as changing a password, has no warning sign
        st.markdown(md(f"**You notice:** {b['notice']}"))
    st.markdown(
        md(
            f"**Then:** {b['steps']} steps, in the [full runbook](https://github.com/vamsialladev/hotel-ai-handoff/blob/main/docs/RUNBOOKS.md)."
        )
    )
    st.markdown(md(f"**Check it worked:** {b['check']}"))
    st.caption("Written for a simulated client. No one has used them in a real outage.")


def main() -> None:
    st.set_page_config(page_title="Handoff Results Explorer", page_icon="🤝", layout="wide")
    st.title("Handoff Results Explorer")
    st.markdown(
        "Can the hotel's own team run these systems when the builder has left? These are the **saved records**."
    )
    st.info(
        "**Simulated client, synthetic data.** The daily checks are real: they look at two public demo apps. "
        "Nothing runs here, and every headline figure has a **Source** button."
    )
    figures = fx.load()
    show = (ready_tab, up_tab, levels_tab, demo_tab, books_tab, evidence_tab)
    for tab, part in zip(st.tabs(fx.SETUP["tabs"]), show, strict=True):
        with tab:
            part(figures)
    footer()


main()
