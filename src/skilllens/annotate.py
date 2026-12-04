"""Our own USAJOBS test set: pick sentences to label, and store the labels.

The sample is 10 sentences from each of 20 postings (8 IT Management, 8 data & analytics,
4 other series), skipping standard template text and very short or very long sentences.
"""
from __future__ import annotations

import json
import random
import re
from collections import Counter
from pathlib import Path

from .demand import GROUPS, series_group
from .text import tokenize

PER_GROUP = {GROUPS[0]: 8, GROUPS[1]: 8, GROUPS[2]: 4}
PER_POSTING = 10
TEMPLATE_SHARE = 0.05


def sent_key(s: str) -> str:
    return re.sub(r"\W+", " ", s.lower()).strip()


def template_sentences(postings: list[dict], share: float = TEMPLATE_SHARE) -> set[str]:
    """Sentences that appear word for word in at least `share` of postings (standard text)."""
    df: Counter = Counter()
    for p in postings:
        df.update({sent_key(s) for s in p.get("sentences", [])})
    return {k for k, c in df.items() if c >= share * len(postings)}


def make_sample(postings: list[dict], seed: int = 42, per_group: dict | None = None,
                per_posting: int = PER_POSTING) -> list[dict]:
    per_group = per_group or PER_GROUP
    rng = random.Random(seed)
    template = template_sentences(postings)
    by_group: dict[str, list[dict]] = {g: [] for g in per_group}
    for p in sorted(postings, key=lambda p: str(p.get("usajobs_id"))):
        g = series_group(p.get("job_series", ""))
        if g in by_group:
            by_group[g].append(p)
    sample = []
    for g, n_post in per_group.items():
        pool = by_group[g][:]
        rng.shuffle(pool)
        seen_titles, chosen = set(), 0
        for p in pool:
            title = (p.get("title") or "").strip().lower()
            cands = [s for s in p.get("sentences", [])
                     if sent_key(s) not in template and 5 <= len(tokenize(s)) <= 60]
            if title in seen_titles or len(cands) < per_posting:
                continue
            seen_titles.add(title)
            picked = sorted(rng.sample(range(len(cands)), per_posting))
            for k, i in enumerate(picked):
                sample.append({"sid": f"{p['usajobs_id']}-{k:02d}", "usajobs_id": str(p["usajobs_id"]),
                               "title": p.get("title", ""), "organization": p.get("organization", ""),
                               "job_series": p.get("job_series", ""), "group": g,
                               "text": cands[i], "tokens": tokenize(cands[i])})
            chosen += 1
            if chosen == n_post:
                break
    return sample


def load_jsonl(path: Path) -> list[dict]:
    path = Path(path)
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def save_jsonl(path: Path, rows: list[dict]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    tmp.replace(path)  # write-then-rename: a crash never leaves a half-written file
