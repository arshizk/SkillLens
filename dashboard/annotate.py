"""Labelling app for our own USAJOBS test set.

Run:  python -m streamlit run dashboard/annotate.py
Reads annotations/usajobs_sample.jsonl and saves every label to annotations/usajobs_gold.jsonl.
"""
from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from skilllens.annotate import load_jsonl, save_jsonl  # noqa: E402
from skilllens.text import highlight_html, phrases_to_spans  # noqa: E402

SAMPLE = ROOT / "annotations" / "usajobs_sample.jsonl"
GOLD = ROOT / "annotations" / "usajobs_gold.jsonl"
ANNOTATOR = "AZK"

st.set_page_config(page_title="SkillLens labelling", page_icon="✏️", layout="wide")
st.markdown("""<style>
mark.skill {background:#dbe7fd; color:#111; border-bottom:3px solid #2563eb; padding:1px 4px; border-radius:4px}
mark.knowledge {background:#fdecc8; color:#111; border-bottom:3px solid #d97706; padding:1px 4px; border-radius:4px}
.sent {font-size:1.25rem; line-height:2.1; padding:14px 18px; border-radius:10px; border:1px solid #8884}
</style>""", unsafe_allow_html=True)

sample = load_jsonl(SAMPLE)
if not sample:
    st.error("No sample yet: run `python scripts/make_annotation_set.py` first.")
    st.stop()
if "gold" not in st.session_state:
    st.session_state.gold = {r["sid"]: r for r in load_jsonl(GOLD)}
gold = st.session_state.gold
if "i" not in st.session_state:
    st.session_state.i = next((k for k, s in enumerate(sample) if s["sid"] not in gold), 0)


def go(k: int) -> None:
    st.session_state.i = max(0, min(len(sample) - 1, k))


def lines(text: str) -> list[str]:
    return [l.strip() for l in text.replace(";", "\n").splitlines() if l.strip()]


s = sample[st.session_state.i]
prev = gold.get(s["sid"], {})

with st.sidebar:
    st.header("Progress")
    st.progress(len(gold) / len(sample), text=f"{len(gold)} of {len(sample)} sentences labelled")
    if st.button("Jump to the first unlabelled sentence"):
        go(next((k for k, x in enumerate(sample) if x["sid"] not in gold), st.session_state.i))
        st.rerun()
    st.divider()
    st.markdown("""**Quick rules** (full rules: `annotations/GUIDELINES.md`)

**Skill** = something you *do*: a verb phrase with its object.
e.g. *analyze large datasets*, *brief senior leaders*

**Knowledge** = something you *know*: a tool, topic, field, method, certification.
e.g. *Python*, *cloud computing*, *statistics*, *RMF*

- Copy the words **exactly** as in the sentence
- Leave out *experience in*, *ability to*, *knowledge of*
- Split lists: *Python, R and SQL* = 3 knowledge lines
- Nothing to mark? Leave both boxes empty and save""")

st.caption(f"Sentence {st.session_state.i + 1} of {len(sample)} · {s['title']} · "
           f"{s['organization']} · series {s['job_series']}")

col_s, col_k = st.columns(2)
skills_txt = col_s.text_area("Skills (one per line)", "\n".join(prev.get("skills", [])),
                             key=f"s-{s['sid']}", height=170)
know_txt = col_k.text_area("Knowledge (one per line)", "\n".join(prev.get("knowledge", [])),
                           key=f"k-{s['sid']}", height=170)
spans, missing = phrases_to_spans(s["tokens"], lines(skills_txt), lines(know_txt))
st.markdown(f"<div class='sent'>{highlight_html(s['tokens'], spans)}</div>", unsafe_allow_html=True)
st.caption("Blue = skill, orange = knowledge. Press Ctrl+Enter in a box to update the highlight.")
if missing:
    st.warning("Not found in the sentence (check spelling): " + " | ".join(missing))

b1, b2, b3, _ = st.columns([1, 2, 1, 3])
if b1.button("◀ Back"):
    go(st.session_state.i - 1)
    st.rerun()
if b2.button("Save and next ▶", type="primary", disabled=bool(missing)):
    gold[s["sid"]] = {"sid": s["sid"], "usajobs_id": s["usajobs_id"], "job_series": s["job_series"],
                      "group": s["group"], "tokens": s["tokens"],
                      "spans": [[x.start, x.end, x.label] for x in spans],
                      "skills": lines(skills_txt), "knowledge": lines(know_txt),
                      "annotator": ANNOTATOR, "saved": datetime.now().isoformat(timespec="seconds")}
    order = {x["sid"]: k for k, x in enumerate(sample)}
    save_jsonl(GOLD, sorted(gold.values(), key=lambda r: order.get(r["sid"], 10 ** 6)))
    go(st.session_state.i + 1)
    st.rerun()
if b3.button("Skip ▶"):
    go(st.session_state.i + 1)
    st.rerun()
if s["sid"] in gold:
    st.success("This sentence is saved. Change it and press Save again to update.")
