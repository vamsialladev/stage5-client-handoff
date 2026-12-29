"""The parts that every tab uses: figures with a Source button, tables, and the evidence tab."""

from __future__ import annotations

from typing import Any

import streamlit as st

from explorer import figures as fx

REPO = "https://github.com/vamsialladev/stage5-client-handoff"
CASE_STUDY = "https://vamsialla.com/projects/production-and-handoff.html"


def md(text: str) -> str:
    """Streamlit reads a pair of dollar signs as a formula, so every one is escaped."""
    return text.replace("$", r"\$")


def table(rows: list[dict[str, Any]]) -> None:
    """A plain table: the text wraps, so a phone shows all of it."""
    st.table([{md(k): md(str(v)) for k, v in row.items()} for row in rows])


def source(f: fx.Figure, key: str) -> None:
    with st.popover("Source", key=f"src-{key}-{f.id}"):
        st.markdown(md(f"**{f.label}:** {fx.value(f)}  \n{fx.basis(f)}"))
        st.code("\n".join(f"{x} = {fx.stored(f.file, x)}" for x in f.fields), language=None, wrap_lines=True)
        st.markdown(f"[{f.file}]({REPO}/blob/main/{f.file})")


def rows(figures: list[fx.Figure], group: str) -> None:
    for f in (x for x in figures if x.group == group):
        name, value, button = st.columns([5, 3, 1.4], vertical_alignment="center")
        name.markdown(md(f.label + (f"  \n:gray[{f.note}]" if f.note else "")))
        value.markdown(md(f"**{fx.value(f)}**"))
        with button:
            source(f, group)


def headline(figures: list[fx.Figure], group: str) -> None:
    main = [f for f in figures if f.group == group]
    for column, f in zip(st.columns(len(main)), main, strict=True):
        with column:
            st.metric(f.label, md(fx.value(f)), help=md(f.note) or None)
            source(f, "top")


def evidence_tab(figures: list[fx.Figure]) -> None:
    text = st.text_input("Search the figures", key="search")
    shown = fx.search(figures, text)
    st.caption(f"Showing {len(shown)} of {len(figures)} figures.")
    st.dataframe(
        [{"Figure": f.label, "Value": fx.value(f), "Basis": fx.basis(f), "File": f.file} for f in shown],
        hide_index=True,
        width="stretch",
    )
    st.subheader("Where the files come from")
    st.markdown("Each source file is an unchanged copy. A test compares its hash with the one written down here.")
    st.dataframe(
        [
            {"File": x["file"], "Taken from": x["from"], "Version": x["version"][:10], "SHA-256": x["sha256"][:16]}
            for x in fx.data("source/SOURCES.json")["files"]
        ],
        hide_index=True,
        width="stretch",
    )


def footer() -> None:
    st.divider()
    st.caption(
        f"[Case study]({CASE_STUDY}) · [Code]({REPO}) · Read-only: no model, no key, no database, no sign-in. "
        "Built by Vamsi Alla."
    )
