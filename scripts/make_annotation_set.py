"""Pick the 200 USAJOBS sentences for our own test set.

Usage:  python scripts/make_annotation_set.py
Reads:  data/processed/usajobs_postings.jsonl
Writes: annotations/usajobs_sample.jsonl (refuses to overwrite once labelling has started)
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from skilllens.annotate import load_jsonl, make_sample, save_jsonl  # noqa: E402


def main() -> None:
    out = ROOT / "annotations" / "usajobs_sample.jsonl"
    if (ROOT / "annotations" / "usajobs_gold.jsonl").exists() and "--force" not in sys.argv:
        raise SystemExit("Labelling has already started (annotations/usajobs_gold.jsonl exists); "
                         "the sample is kept as it is.")
    postings = load_jsonl(ROOT / "data" / "processed" / "usajobs_postings.jsonl")
    if not postings:
        raise SystemExit("Run scripts/clean_usajobs.py first.")
    sample = make_sample(postings)
    save_jsonl(out, sample)
    print(f"Saved {len(sample)} sentences from {len({s['usajobs_id'] for s in sample})} postings to {out}")
    print("Postings per group:", dict(Counter(s["group"] for s in sample[::10])))
    print("Example:", json.dumps(sample[0]["text"])[:150])


if __name__ == "__main__":
    main()
