"""Error analysis and paired significance tests for span predictions.

Every gold span gets exactly one outcome:

  correct      a prediction with the same start, end and label
  boundary     a prediction with the same label overlaps it, but start or end differ
               (sub-types: too_short = prediction inside the gold span,
                too_long = prediction covers the gold span, shifted = neither)
  wrong_label  only a prediction with the other label overlaps it (and that prediction
               overlaps no gold span of its own label: nested knowledge inside a
               predicted skill counts as missed, not as a wrong label)
  missed       no prediction overlaps it

and every prediction that overlaps no gold span at all is `spurious`.
"""
from __future__ import annotations

from collections import Counter

from .schemas import Span

GOLD_OUTCOMES = ("correct", "boundary", "wrong_label", "missed")
BOUNDARY_TYPES = ("too_short", "too_long", "shifted")


def _overlap(a: Span, b: Span) -> bool:
    return a.start < b.end and b.start < a.end


def boundary_type(pred: Span, gold: Span) -> str:
    if gold.start <= pred.start and pred.end <= gold.end:
        return "too_short"
    if pred.start <= gold.start and gold.end <= pred.end:
        return "too_long"
    return "shifted"


def classify_sentence(pred: list[Span], gold: list[Span]) -> list[tuple[str, Span, Span | None]]:
    """Outcome of each gold span and each spurious prediction in one sentence.

    Returns (outcome, gold_or_pred_span, matched_prediction) tuples; for boundary
    errors the outcome is 'boundary:<type>'.
    """
    out: list[tuple[str, Span, Span | None]] = []
    pred_set = set(pred)
    for g in gold:
        if g in pred_set:
            out.append(("correct", g, g))
            continue
        same = [p for p in pred if p.label == g.label and _overlap(p, g)]
        if same:
            p = max(same, key=lambda p: min(p.end, g.end) - max(p.start, g.start))
            out.append(("boundary:" + boundary_type(p, g), g, p))
            continue
        # skills often contain knowledge spans, so a prediction that overlaps a gold span
        # of its own label is not counted as a wrong label for the nested span
        other = [p for p in pred if p.label != g.label and _overlap(p, g)
                 and not any(h.label == p.label and _overlap(p, h) for h in gold)]
        if other:
            out.append(("wrong_label", g, other[0]))
        else:
            out.append(("missed", g, None))
    for p in pred:
        if not any(_overlap(p, g) for g in gold):
            out.append(("spurious", p, p))
    return out


def error_counts(preds: list[list[Span]], golds: list[list[Span]]) -> dict[str, int]:
    """Totals over a test set: gold outcomes, boundary sub-types and spurious predictions."""
    if len(preds) != len(golds):
        raise ValueError("preds and golds must have the same length")
    c: Counter[str] = Counter()
    for p, g in zip(preds, golds):
        for outcome, _, _ in classify_sentence(p, g):
            c[outcome] += 1
            if outcome.startswith("boundary:"):
                c["boundary"] += 1
    keys = list(GOLD_OUTCOMES) + ["boundary:" + t for t in BOUNDARY_TYPES] + ["spurious"]
    res = {k: c[k] for k in keys}
    res["gold"] = sum(c[k] for k in GOLD_OUTCOMES)
    return res


# ---------- paired bootstrap ----------

def _sentence_counts(preds: list[list[Span]], golds: list[list[Span]], mode: str) -> list[tuple[int, int, int]]:
    """(true positives, predictions, gold spans) per sentence, matching evaluate.py."""
    from .evaluate import _matches
    from .schemas import LABELS

    rows = []
    for p, g in zip(preds, golds):
        tp = sum(_matches([s for s in p if s.label == lab], [s for s in g if s.label == lab], mode) for lab in LABELS)
        rows.append((tp, len(p), len(g)))
    return rows


def paired_bootstrap(preds_a: list[list[Span]], preds_b: list[list[Span]], golds: list[list[Span]],
                     mode: str = "strict", n: int = 10_000, seed: int = 0) -> dict[str, float]:
    """Is model A's overall F1 different from model B's on the same sentences?

    Resamples sentences with replacement (the same sample for both models) and
    returns the observed difference A - B, its 95% interval and a two-sided p-value.
    """
    if not (len(preds_a) == len(preds_b) == len(golds)):
        raise ValueError("all inputs must have the same length")
    import numpy as np

    ca = np.array(_sentence_counts(preds_a, golds, mode), dtype=np.int64).reshape(-1, 3)
    cb = np.array(_sentence_counts(preds_b, golds, mode), dtype=np.int64).reshape(-1, 3)

    def f1(tot):  # tot[..., 0..2] = tp, pred, gold
        den = tot[..., 1] + tot[..., 2]
        return np.where(den > 0, 2 * tot[..., 0] / np.maximum(den, 1), 0.0)

    m = len(golds)
    observed = float(f1(ca.sum(0)) - f1(cb.sum(0)))
    rng = np.random.default_rng(seed)
    parts = []
    for start in range(0, n, 500):
        idx = rng.integers(0, m, size=(min(500, n - start), m))
        parts.append(f1(ca[idx].sum(1)) - f1(cb[idx].sum(1)))
    diffs = np.sort(np.concatenate(parts))
    below, above = float((diffs <= 0).mean()), float((diffs >= 0).mean())
    return {
        "diff": observed,
        "ci_low": float(diffs[int(0.025 * n)]),
        "ci_high": float(diffs[int(0.975 * n) - 1]),
        "p_value": min(1.0, 2 * min(below, above)),
        "n_boot": n,
    }
