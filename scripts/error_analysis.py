"""Error analysis and paired significance tests for the final models.

Needs reports/predictions_final.json (downloaded from notebooks/final_evaluation_colab.ipynb)
and SkillSpan in data/raw/skillspan (python scripts/download_skillspan.py).

Writes reports/error_analysis.md and reports/error_types.png.

    python scripts/error_analysis.py
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from skilllens.data import load_skillspan  # noqa: E402
from skilllens.errors import classify_sentence, error_counts, paired_bootstrap  # noqa: E402
from skilllens.evaluate import evaluate  # noqa: E402
from skilllens.schemas import Span  # noqa: E402

REPORTS = ROOT / "reports"
SET_NAMES = {"skillspan_test": "SkillSpan test", "usajobs": "USAJOBS (ours)"}
PAIRS = [("M1", "B1"), ("M1", "M2"), ("M1", "B0"), ("B1", "M2")]
N_BOOT = 10_000


def short(model: str) -> str:
    return model.split()[0]  # "M1 jobspanbert-base-cased" -> "M1"


def load_sets():
    test = load_skillspan("test", ROOT / "data" / "raw" / "skillspan")
    gold_us = [json.loads(l) for l in open(ROOT / "annotations" / "usajobs_gold.jsonl", encoding="utf-8") if l.strip()]
    return {
        "skillspan_test": ([s.tokens for s in test], [s.gold for s in test]),
        "usajobs": ([g["tokens"] for g in gold_us], [[Span(a, b, l) for a, b, l in g["spans"]] for g in gold_us]),
    }


def show(tokens, span: Span | None) -> str:
    return "–" if span is None else "“" + " ".join(tokens[span.start:span.end]) + "”"


def main() -> None:
    data = json.load(open(REPORTS / "predictions_final.json", encoding="utf-8"))
    preds = {short(m): {s: [[Span(a, b, l) for a, b, l in p] for p in v] for s, v in sets.items()}
             for m, sets in data["predictions"].items()}
    sets = load_sets()
    for m in preds:
        for s, (toks, golds) in sets.items():
            if s in preds[m] and len(preds[m][s]) != len(golds):
                raise SystemExit(f"{m} on {s}: {len(preds[m][s])} predictions for {len(golds)} sentences")

    md = ["# Error analysis and significance tests", "",
          f"Predictions from `reports/predictions_final.json` (repo commit {data['meta'].get('repo_commit', '?')}, "
          f"seed {data['meta'].get('seed', '?')}). Made by `scripts/error_analysis.py`.", ""]

    # ---- 1. F1 check (must match results_final.json) ----
    md += ["## 1. Scores recomputed from the saved predictions", "",
           "| Model | Test set | Strict F1 | Partial F1 |", "| --- | --- | --- | --- |"]
    for m in sorted(preds):
        for s, (_, golds) in sets.items():
            if s in preds[m]:
                r = evaluate(preds[m][s], golds)
                md.append(f"| {m} | {SET_NAMES[s]} | {r['strict']['overall']['f1']:.3f} | {r['partial']['overall']['f1']:.3f} |")

    # ---- 2. error types ----
    md += ["", "## 2. What happens to each gold span", "",
           "Each gold span is *correct* (exact match), a *boundary* error (same label overlaps, but start or end differ), "
           "*wrong label*, or *missed* (nothing overlaps). *Spurious* = predictions that overlap no gold span.", "",
           "| Model | Test set | Gold spans | Correct | Boundary | – too short | – too long | – shifted | Wrong label | Missed | Spurious |",
           "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    counts = {}
    for m in sorted(preds):
        for s, (_, golds) in sets.items():
            if s not in preds[m]:
                continue
            c = counts[(m, s)] = error_counts(preds[m][s], golds)
            pct = lambda k: f"{c[k]} ({100 * c[k] / c['gold']:.0f}%)"
            md.append(f"| {m} | {SET_NAMES[s]} | {c['gold']} | {pct('correct')} | {pct('boundary')} | "
                      f"{c['boundary:too_short']} | {c['boundary:too_long']} | {c['boundary:shifted']} | "
                      f"{pct('wrong_label')} | {pct('missed')} | {c['spurious']} |")

    # ---- 3. paired bootstrap ----
    md += ["", "## 3. Are the differences real? Paired bootstrap", "",
           f"Both models are scored on the same {N_BOOT:,} resamples of sentences. "
           "A difference is significant at the 5% level when its 95% interval does not include 0.", "",
           "| Comparison | Test set | F1 | Difference | 95% interval | p-value | Significant? |",
           "| --- | --- | --- | --- | --- | --- | --- |"]
    tests = {}
    for a, b in PAIRS:
        if a not in preds or b not in preds:
            continue
        for s, (_, golds) in sets.items():
            if s not in preds[a] or s not in preds[b]:
                continue
            for mode in ("strict", "partial"):
                r = tests[(a, b, s, mode)] = paired_bootstrap(preds[a][s], preds[b][s], golds, mode, n=N_BOOT)
                sig = "yes" if r["ci_low"] > 0 or r["ci_high"] < 0 else "no"
                p = "< 0.001" if r["p_value"] < 0.001 else f"{r['p_value']:.3f}"
                md.append(f"| {a} vs {b} | {SET_NAMES[s]} | {mode} | {r['diff']:+.3f} | "
                          f"[{r['ci_low']:+.3f}, {r['ci_high']:+.3f}] | {p} | {sig} |")

    # ---- 4. examples ----
    if "M1" in preds:
        toks, golds = sets["usajobs"]
        rows = [(k, o, g, p) for k in range(len(golds)) for o, g, p in classify_sentence(preds["M1"]["usajobs"][k], golds[k])
                if o != "correct"]
        rng = random.Random(0)
        md += ["", "## 4. JobSpanBERT errors on our USAJOBS set: random examples", "",
               "| Error | Label | Gold (our annotation) | JobSpanBERT |", "| --- | --- | --- | --- |"]
        for kind in ("boundary", "missed", "spurious", "wrong_label"):
            pick = [r for r in rows if r[1].startswith(kind)]
            for k, o, g, p in rng.sample(pick, min(5, len(pick))):
                gold_txt = "–" if o == "spurious" else show(toks[k], g)
                md.append(f"| {o.replace('boundary:', 'boundary, ').replace('_', ' ')} | {g.label} | {gold_txt} | {show(toks[k], p)} |")

    (REPORTS / "error_analysis.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("wrote reports/error_analysis.md")

    # ---- figure ----
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    keys = [("correct", "Correct", "#2a78d6"), ("boundary", "Boundary error", "#e3a33b"),
            ("wrong_label", "Wrong label", "#9b6bd6"), ("missed", "Missed", "#c9c9c4")]
    rows = [(m, s) for s in sets for m in sorted(preds) if (m, s) in counts]
    fig, ax = plt.subplots(figsize=(8, 0.45 * len(rows) + 1.4))
    for i, (m, s) in enumerate(rows):
        left, c = 0.0, counts[(m, s)]
        for k, lab, col in keys:
            w = 100 * c[k] / c["gold"]
            ax.barh(i, w, left=left, color=col, label=lab if i == 0 else None, height=0.65)
            if w >= 7:
                ax.text(left + w / 2, i, f"{w:.0f}%", ha="center", va="center", fontsize=8, color="white" if k != "missed" else "#333")
            left += w
    ax.set_yticks(range(len(rows)), [f"{m} · {SET_NAMES[s]}" for m, s in rows])
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of gold spans (%)")
    ax.set_title("What happens to each gold span", loc="left", fontsize=11, pad=30)
    ax.legend(ncol=4, loc="lower left", bbox_to_anchor=(0, 1.0), frameon=False, fontsize=8)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    fig.tight_layout()
    fig.savefig(REPORTS / "error_types.png", dpi=150)
    print("wrote reports/error_types.png")


if __name__ == "__main__":
    main()
