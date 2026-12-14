"""SkillLens REST API.

Run:   uvicorn skilllens.api:app --app-dir src --reload
Docs:  http://127.0.0.1:8000/docs  (interactive, try every endpoint there)

Skill-demand endpoints read data/skilllens.sqlite (built by scripts/build_db.py).
/extract runs the dictionary baseline (B0) live; the fine-tuned JobSpanBERT runs on a
GPU in Colab, and its output is what the demand endpoints serve.
"""
from __future__ import annotations

import os
import time
from collections import defaultdict, deque
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from . import store
from .demand import GROUPS
from .text import spans_to_dicts, tokenize

ROOT = Path(__file__).resolve().parents[2]
LABELS = ("Skill", "Knowledge")

app = FastAPI(title="SkillLens API", version="0.2.0",
              description="Skills extracted from US federal data and IT job postings, linked to ESCO.")


# ---- rate limit: at most SKILLLENS_RATE_LIMIT requests per client per minute (0 = off) ----
_hits: dict[str, deque] = defaultdict(deque)


def rate_limit() -> int:
    return int(os.environ.get("SKILLLENS_RATE_LIMIT", "60"))


@app.middleware("http")
async def limit_requests(request: Request, call_next):
    limit = rate_limit()
    if limit > 0 and request.url.path != "/health":
        now, hits = time.monotonic(), _hits[request.client.host if request.client else "unknown"]
        while hits and now - hits[0] > 60:
            hits.popleft()
        if len(hits) >= limit:
            return JSONResponse({"detail": f"Too many requests: limit is {limit} per minute"}, status_code=429,
                                headers={"Retry-After": "60"})
        hits.append(now)
    return await call_next(request)


def db_path() -> Path:
    return Path(os.environ.get("SKILLLENS_DB", ROOT / "data" / "skilllens.sqlite"))


@contextmanager
def connect():
    path = db_path()
    if not path.exists():
        raise HTTPException(503, "Database not built yet: run python scripts/build_db.py")
    con = store.connect(path)
    try:
        yield con
    finally:
        con.close()


def check(label: str | None, group: str | None) -> None:
    if label is not None and label not in LABELS:
        raise HTTPException(422, f"label must be one of {list(LABELS)}")
    if group is not None and group not in GROUPS:
        raise HTTPException(422, f"group must be one of {list(GROUPS)}")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "database": db_path().exists()}


@app.get("/summary")
def get_summary() -> dict:
    with connect() as con:
        return store.summary(con)


@app.get("/skills/top")
def top_skills(label: str | None = None, group: str | None = None,
               n: int = Query(20, ge=1, le=100)) -> list[dict]:
    """Most requested ESCO skills: share of postings that mention each at least once."""
    check(label, group)
    with connect() as con:
        return store.top_skills(con, label, group, n)


@app.get("/skills/search")
def search(q: str = Query(..., min_length=2), n: int = Query(20, ge=1, le=100)) -> list[dict]:
    with connect() as con:
        return store.search_skills(con, q, n)


@app.get("/skills/{esco_label}")
def skill_detail(esco_label: str, group: str | None = None, limit: int = Query(20, ge=1, le=200)) -> dict:
    """How postings word one ESCO skill, and which postings ask for it."""
    check(None, group)
    with connect() as con:
        postings = store.postings_with_skill(con, esco_label, group, limit)
        if not postings:
            raise HTTPException(404, f"No postings linked to '{esco_label}'")
        return {"skill": esco_label, "phrases": store.phrases_for_skill(con, esco_label),
                "postings": postings}


class ExtractRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=20000,
                      examples=["You will build data pipelines in Python and communicate results to stakeholders."])


@lru_cache(maxsize=1)
def baseline():
    from .data import load_skillspan
    from .extract.dictionary import DictionaryExtractor
    try:
        train = load_skillspan("train")
    except FileNotFoundError as exc:
        raise HTTPException(503, "SkillSpan not found: run python scripts/download_skillspan.py") from exc
    return DictionaryExtractor(min_precision=0.2).fit(train)


@app.post("/extract")
def extract(req: ExtractRequest) -> dict:
    """Find Skill and Knowledge phrases in a piece of text with the dictionary baseline (B0)."""
    tokens = tokenize(req.text)
    return {"model": "B0 dictionary baseline", "tokens": len(tokens),
            "spans": spans_to_dicts(tokens, baseline().extract(tokens))}
