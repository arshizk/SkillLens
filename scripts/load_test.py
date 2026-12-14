"""Load test: how fast does the API answer? Reports median and 95th-percentile times.

Sends real job-ad sentences (from our labelled USAJOBS set) to POST /extract and asks the
demand endpoints, one request after another, inside this process (no network). Needs
data/skilllens.sqlite and SkillSpan in data/raw/skillspan.

    python scripts/load_test.py            (200 requests per endpoint)
    python scripts/load_test.py 500
"""
from __future__ import annotations

import json
import os
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
os.environ["SKILLLENS_RATE_LIMIT"] = "0"  # the limit would stop the test itself

from fastapi.testclient import TestClient  # noqa: E402

from skilllens import api  # noqa: E402


def measure(send, n: int) -> dict:
    times = []
    for i in range(n):
        t = time.perf_counter()
        r = send(i)
        times.append(1000 * (time.perf_counter() - t))
        if r.status_code != 200:
            raise SystemExit(f"request failed with {r.status_code}: {r.text[:200]}")
    times.sort()
    return {"requests": n, "median_ms": statistics.median(times), "p95_ms": times[int(0.95 * n) - 1],
            "max_ms": times[-1]}


def main() -> None:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    gold = [json.loads(l) for l in open(ROOT / "annotations" / "usajobs_gold.jsonl", encoding="utf-8") if l.strip()]
    texts = [" ".join(g["tokens"]) for g in gold]
    paragraphs = [" ".join(texts[i:i + 10]) for i in range(0, len(texts), 10)]  # ~ one posting section
    c = TestClient(api.app)
    c.post("/extract", json={"text": "warm up"})  # builds the dictionary once
    runs = {
        "POST /extract (one sentence)": lambda i: c.post("/extract", json={"text": texts[i % len(texts)]}),
        "POST /extract (10 sentences)": lambda i: c.post("/extract", json={"text": paragraphs[i % len(paragraphs)]}),
        "GET /skills/top": lambda i: c.get("/skills/top", params={"n": 20}),
        "GET /skills/search": lambda i: c.get("/skills/search", params={"q": ["data", "python", "cyber"][i % 3]}),
    }
    rows = []
    print(f"{'endpoint':32} {'median ms':>10} {'p95 ms':>8} {'max ms':>8}")
    for name, send in runs.items():
        r = measure(send, n)
        rows.append({"endpoint": name, **{k: round(v, 1) if isinstance(v, float) else v for k, v in r.items()}})
        print(f"{name:32} {r['median_ms']:10.1f} {r['p95_ms']:8.1f} {r['max_ms']:8.1f}")
    out = ROOT / "reports" / "load_test.json"
    out.write_text(json.dumps({"python": sys.version.split()[0], "results": rows}, indent=1), encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
