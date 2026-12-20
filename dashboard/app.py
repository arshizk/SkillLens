"""SkillLens dashboard.

Run:  streamlit run dashboard/app.py
Needs data/skilllens.sqlite (python scripts/build_db.py) and, for the live extractor,
SkillSpan in data/raw/skillspan (python scripts/download_skillspan.py).
"""
from __future__ import annotations

import sys
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from skilllens import store  # noqa: E402
from skilllens.demand import GROUPS  # noqa: E402
from skilllens.text import highlight_html, tokenize  # noqa: E402

DB = ROOT / "data" / "skilllens.sqlite"
BLUE, GREY = "#2563eb", "#b8b5ad"

st.set_page_config(page_title="SkillLens", page_icon="🔍", layout="wide")
st.markdown("""<style>
mark.skill {background:#dbe7fd; border-bottom:3px solid #2563eb; padding:1px 4px; border-radius:4px}
mark.knowledge {background:#fdecc8; border-bottom:3px solid #d97706; padding:1px 4px; border-radius:4px}
.readout {font-size:1.05rem; line-height:2}
</style>""", unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def query(fn_name: str, *args):
    con = store.connect(DB)
    try:
        return getattr(store, fn_name)(con, *args)
    finally:
        con.close()


@st.cache_resource(show_spinner="Loading the dictionary baseline ...")
def baseline():
    from skilllens.data import load_skillspan
    from skilllens.extract.dictionary import DictionaryExtractor
    train = ROOT / "data" / "raw" / "skillspan" / "train.json"
    if not train.exists():  # online demo: fetch the public training split once
        import urllib.request
        train.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(
            "https://raw.githubusercontent.com/kris927b/SkillSpan/main/data/json/train.json", train)
    return DictionaryExtractor(min_precision=0.2).fit(load_skillspan("train", train.parent))


def bars(rows: list[dict], highlight: str | None = None, height: int = 420):
    df = pd.DataFrame(rows)
    if df.empty:
        st.info("No linked skills for this selection.")
        return
    df["pct"] = (df["share"] * 100).round(1)
    df["colour"] = [BLUE if (highlight is None or s == highlight) else GREY for s in df["skill"]]
    base = alt.Chart(df).encode(y=alt.Y("skill:N", sort="-x", title=None, axis=alt.Axis(labelLimit=320)))
    chart = base.mark_bar(cornerRadiusEnd=3).encode(
        x=alt.X("pct:Q", title="Share of postings that mention it (%)"),
        color=alt.Color("colour:N", scale=None),
        tooltip=[alt.Tooltip("skill:N", title="ESCO skill"), alt.Tooltip("postings:Q", title="Postings"),
                 alt.Tooltip("pct:Q", title="Share (%)")])
    text = base.mark_text(align="left", dx=4, color="#9ca3af", fontWeight="bold").encode(x="pct:Q", text=alt.Text("pct:Q", format=".0f"))
    st.altair_chart((chart + text).properties(height=height), width="stretch")


st.title("SkillLens")
st.caption("Which skills do US federal data and IT job postings ask for? "
           "Skills extracted with fine-tuned JobSpanBERT and linked to the EU's ESCO skills list.")

if not DB.exists():
    st.error("Database not found. Run `python scripts/build_db.py` in the SkillLens folder, then refresh.")
    st.stop()

info = query("summary")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Job postings", f"{info['postings']:,}")
c2.metric("Skill phrases found", f"{info['mentions']:,}")
c3.metric("Linked to ESCO", f"{info['linked_share']:.0%}")
c4.metric("Latest posting", info["posted_to"] or "?",
          help=f"Postings were published between {info['posted_from']} and {info['posted_to']}; "
               "some federal announcements stay open for up to a year.")

with st.sidebar:
    st.header("Filters")
    group = st.selectbox("Job-series group", ["All postings", *GROUPS])
    group = None if group == "All postings" else group
    kind = st.radio("Type", ["Both", "Skill", "Knowledge"], horizontal=True,
                    help="Skill = something you do; Knowledge = something you know")
    kind = None if kind == "Both" else kind
    n = st.slider("How many to show", 5, 30, 15)
    st.caption(f"{query('count_postings', group):,} postings in this selection")
    st.divider()
    st.caption("Source: USAJOBS API snapshots · model: JobSpanBERT (SkillSpan dev F1 0.554) · "
               "linker: all-mpnet-base-v2, cosine ≥ 0.75")

tab1, tab2, tab3, tab5, tab4 = st.tabs(["Top skills", "Compare roles", "Explore a skill", "Inside a posting", "Try the extractor"])

with tab1:
    st.subheader("Most requested skills" + (f" in {group}" if group else ""))
    bars(query("top_skills", kind, group, n), height=28 * n)
    st.caption("Share = postings that mention the skill at least once. Repeated standard text "
               "(in 5% or more of postings) is removed before counting.")

with tab2:
    st.subheader("IT Management vs data & analytics roles")
    left, right = st.columns(2)
    with left:
        st.markdown(f"**{GROUPS[0]}** · {info['groups'][GROUPS[0]]} postings")
        bars(query("top_skills", kind, GROUPS[0], 10), height=300)
    with right:
        st.markdown(f"**{GROUPS[1]}** · {info['groups'][GROUPS[1]]} postings")
        bars(query("top_skills", kind, GROUPS[1], 10), height=300)
    st.caption("Small groups have wide uncertainty: see reports/skill_demand.md for 95% intervals.")

with tab3:
    top = query("top_skills", kind, group, 30)
    if top:
        pick = st.selectbox("ESCO skill", [r["skill"] for r in top])
        a, b = st.columns([1, 2])
        with a:
            st.markdown("**How postings word it**")
            st.dataframe(pd.DataFrame(query("phrases_for_skill", pick, 15)), hide_index=True,
                         width="stretch")
        with b:
            st.markdown("**Postings that ask for it**")
            st.dataframe(pd.DataFrame(query("postings_with_skill", pick, group, 100)), hide_index=True,
                         width="stretch")

with tab5:
    st.subheader("What JobSpanBERT found in a real posting")
    find = st.text_input("Search by job title or agency", placeholder="e.g. data scientist, Census, cyber")
    options = query("list_postings", group, find, 600)
    if not options:
        st.info("No postings match.")
    else:
        labels = {p["usajobs_id"]: f"{p['title']} · {p['organization']} · {p['posted']}" for p in options}
        pid = st.selectbox(f"{len(options)} postings", list(labels), format_func=labels.get)
        d = query("posting_detail", pid)
        st.markdown(f"**{d['title']}** · {d['organization']}  \n{d['job_series']} {d['job_series_name']} · "
                    f"{d['grade']} · {d['location']} · posted {d['posted']}")
        found = pd.DataFrame(d["found"])
        if found.empty:
            st.info("No skills found outside the template text.")
        else:
            k1, k2, k3 = st.columns(3)
            k1.metric("Skills", int((found["label"] == "Skill").sum()))
            k2.metric("Knowledge", int((found["label"] == "Knowledge").sum()))
            k3.metric("Linked to ESCO", f"{found['linked'].mean():.0%}")
            show = found.rename(columns={"label": "Type", "phrase": "Phrase in the posting",
                                         "esco_label": "ESCO skill", "score": "Similarity"})
            st.dataframe(show[["Type", "Phrase in the posting", "ESCO skill", "Similarity"]],
                         hide_index=True, width="stretch", height=420)
            st.caption("ESCO skill is empty when no ESCO skill was similar enough (cosine below 0.75, "
                       "or 0.85 for one-word phrases).")

with tab4:
    st.subheader("Find skills in any job ad text")
    st.caption("Live demo with the dictionary baseline (B0). The fine-tuned model runs on a GPU in Colab.")
    text = st.text_area("Paste a sentence or a job description",
                        "You will build data pipelines in Python and SQL, troubleshoot network problems "
                        "and communicate results to stakeholders.", height=140)
    if st.button("Find skills", type="primary") and text.strip():
        try:
            tokens = tokenize(text)
            spans = baseline().extract(tokens)
            st.markdown(f"<div class='readout'>{highlight_html(tokens, spans)}</div>", unsafe_allow_html=True)
            st.caption(f"{sum(s.label == 'Skill' for s in spans)} skills (blue) · "
                       f"{sum(s.label == 'Knowledge' for s in spans)} knowledge (orange)")
        except OSError:
            st.error("Could not load SkillSpan: run `python scripts/download_skillspan.py` first.")
