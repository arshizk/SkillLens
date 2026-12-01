"""Build the SkillLens database used by the API and the dashboard.

Usage:  python scripts/build_db.py
Reads:  data/processed/usajobs_extracted.jsonl and reports/extraction_run.json
Writes: data/skilllens.sqlite (stays local, not committed)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from skilllens.store import build, connect, summary  # noqa: E402


def main() -> None:
    src = ROOT / "data" / "processed" / "usajobs_extracted.jsonl"
    if not src.exists():
        raise SystemExit("Put usajobs_extracted.jsonl from Colab into data/processed/ first.")
    meta_path = ROOT / "reports" / "extraction_run.json"
    tau = float(json.loads(meta_path.read_text()).get("tau", 0.75)) if meta_path.exists() else 0.75
    postings = [json.loads(l) for l in src.read_text(encoding="utf-8").splitlines() if l.strip()]
    db = ROOT / "data" / "skilllens.sqlite"
    con = connect(db, read_only=False)
    counts = build(con, postings, tau)
    info = summary(con)
    con.close()
    print(f"Built {db}: {counts['postings']} postings, {counts['mentions']:,} phrases, "
          f"{counts['linked']:,} linked to ESCO ({info['linked_share']:.0%})")
    print("Postings per group:", info["groups"])


if __name__ == "__main__":
    main()
