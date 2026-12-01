"""The SkillLens database: postings and the skills mentioned in them.

Built once from the Colab output (data/processed/usajobs_extracted.jsonl) into a SQLite
file, then read by the API and the dashboard. SQLite ships with Python, so nothing extra
has to be installed; the SQL is plain enough to also run on DuckDB.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

from .demand import GROUPS, is_linked, series_group

SCHEMA = (
    "CREATE TABLE postings (usajobs_id VARCHAR PRIMARY KEY, title VARCHAR, organization VARCHAR, "
    "job_series VARCHAR, job_series_name VARCHAR, series_group VARCHAR, grade VARCHAR, "
    "location VARCHAR, posted VARCHAR)",
    "CREATE TABLE mentions (usajobs_id VARCHAR, label VARCHAR, phrase VARCHAR, esco_uri VARCHAR, "
    "esco_label VARCHAR, esco_type VARCHAR, score DOUBLE, linked INTEGER)",
)
POSTING_COLS = ("usajobs_id", "title", "organization", "job_series", "job_series_name",
                "series_group", "grade", "location", "posted")


def connect(path: str | Path, read_only: bool = True) -> sqlite3.Connection:
    """Open the database; read-only connections cannot change it by accident."""
    path = Path(path)
    if read_only:
        return sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True, check_same_thread=False)
    return sqlite3.connect(str(path))


def build(con, postings: list[dict], tau: float) -> dict:
    """(Re)create both tables from extracted postings; returns row counts."""
    for table in ("mentions", "postings"):
        con.execute(f"DROP TABLE IF EXISTS {table}")
    for ddl in SCHEMA:
        con.execute(ddl)
    prow, mrow, seen = [], [], set()
    for p in postings:
        pid = str(p.get("usajobs_id") or "")
        if not pid or pid in seen:
            continue
        seen.add(pid)
        rec = dict(p, usajobs_id=pid, series_group=series_group(p.get("job_series", "")))
        prow.append(tuple(str(rec.get(c) or "") for c in POSTING_COLS))
        for s in p.get("spans", []):
            mrow.append((pid, s.get("label", ""), s.get("norm") or s.get("text", "").lower(),
                         s.get("esco_uri", ""), s.get("esco_label", ""), s.get("esco_type", ""),
                         float(s.get("score", 0.0)), int(is_linked(s, tau))))
    con.executemany(f"INSERT INTO postings VALUES ({', '.join('?' * len(POSTING_COLS))})", prow)
    con.executemany("INSERT INTO mentions VALUES (?, ?, ?, ?, ?, ?, ?, ?)", mrow)
    con.execute("CREATE INDEX IF NOT EXISTS idx_mentions_label ON mentions (esco_label, linked)")
    con.commit()
    return {"postings": len(prow), "mentions": len(mrow), "linked": sum(r[-1] for r in mrow)}


def _filters(label: str | None, group: str | None) -> tuple[str, list]:
    sql, params = "", []
    if label:
        sql += " AND m.label = ?"
        params.append(label)
    if group:
        sql += " AND p.series_group = ?"
        params.append(group)
    return sql, params


def count_postings(con, group: str | None = None) -> int:
    if group:
        return con.execute("SELECT COUNT(*) FROM postings WHERE series_group = ?", [group]).fetchone()[0]
    return con.execute("SELECT COUNT(*) FROM postings").fetchone()[0]


def summary(con) -> dict:
    n_post = count_postings(con)
    n_ment, n_link = con.execute("SELECT COUNT(*), COALESCE(SUM(linked), 0) FROM mentions").fetchone()
    lo, hi = con.execute("SELECT MIN(posted), MAX(posted) FROM postings WHERE posted <> ''").fetchone()
    groups = {g: count_postings(con, g) for g in GROUPS}
    return {"postings": n_post, "mentions": n_ment, "linked_mentions": int(n_link),
            "linked_share": (n_link / n_ment) if n_ment else 0.0, "posted_from": lo, "posted_to": hi,
            "groups": groups}


def top_skills(con, label: str | None = None, group: str | None = None, n: int = 20) -> list[dict]:
    """ESCO skills mentioned by the most postings (each posting counts once per skill)."""
    total = count_postings(con, group)
    extra, params = _filters(label, group)
    rows = con.execute(
        "SELECT m.esco_label, COUNT(DISTINCT m.usajobs_id) AS k FROM mentions m "
        "JOIN postings p ON p.usajobs_id = m.usajobs_id "
        f"WHERE m.linked = 1{extra} GROUP BY m.esco_label ORDER BY k DESC, m.esco_label LIMIT ?",
        params + [int(n)]).fetchall()
    return [{"skill": s, "postings": k, "share": k / total if total else 0.0} for s, k in rows]


def postings_with_skill(con, esco_label: str, group: str | None = None, limit: int = 50) -> list[dict]:
    extra, params = _filters(None, group)
    rows = con.execute(
        "SELECT DISTINCT p.usajobs_id, p.title, p.organization, p.job_series, p.grade, p.location, p.posted "
        "FROM mentions m JOIN postings p ON p.usajobs_id = m.usajobs_id "
        f"WHERE m.linked = 1 AND m.esco_label = ?{extra} ORDER BY p.posted DESC, p.usajobs_id LIMIT ?",
        [esco_label] + params + [int(limit)]).fetchall()
    keys = ("usajobs_id", "title", "organization", "job_series", "grade", "location", "posted")
    return [dict(zip(keys, r)) for r in rows]


def phrases_for_skill(con, esco_label: str, n: int = 10) -> list[dict]:
    """How postings actually word a skill (the phrases linked to it)."""
    rows = con.execute(
        "SELECT phrase, COUNT(*) AS c FROM mentions WHERE linked = 1 AND esco_label = ? "
        "GROUP BY phrase ORDER BY c DESC, phrase LIMIT ?", [esco_label, int(n)]).fetchall()
    return [{"phrase": p, "mentions": c} for p, c in rows]


def search_skills(con, q: str, n: int = 20) -> list[dict]:
    rows = con.execute(
        "SELECT esco_label, COUNT(DISTINCT usajobs_id) AS k FROM mentions "
        "WHERE linked = 1 AND LOWER(esco_label) LIKE ? GROUP BY esco_label ORDER BY k DESC, esco_label LIMIT ?",
        [f"%{q.lower().strip()}%", int(n)]).fetchall()
    return [{"skill": s, "postings": k} for s, k in rows]


def list_postings(con, group: str | None = None, q: str = "", limit: int = 600) -> list[dict]:
    """Postings for a picker, newest first; q filters on title or organisation."""
    sql = "SELECT usajobs_id, title, organization, posted FROM postings WHERE 1 = 1"
    params: list = []
    if group:
        sql += " AND series_group = ?"
        params.append(group)
    if q.strip():
        sql += " AND (LOWER(title) LIKE ? OR LOWER(organization) LIKE ?)"
        params += [f"%{q.lower().strip()}%"] * 2
    rows = con.execute(sql + " ORDER BY posted DESC, usajobs_id LIMIT ?", params + [int(limit)]).fetchall()
    return [dict(zip(("usajobs_id", "title", "organization", "posted"), r)) for r in rows]


def posting_detail(con, usajobs_id: str) -> dict | None:
    """One posting with every phrase the model found in it (each distinct phrase once)."""
    row = con.execute(f"SELECT {', '.join(POSTING_COLS)} FROM postings WHERE usajobs_id = ?",
                      [usajobs_id]).fetchone()
    if row is None:
        return None
    rows = con.execute(
        "SELECT label, phrase, MAX(linked), MAX(score), "
        "MAX(CASE WHEN linked = 1 THEN esco_label ELSE '' END) FROM mentions "
        "WHERE usajobs_id = ? GROUP BY label, phrase ORDER BY label DESC, MAX(linked) DESC, phrase",
        [usajobs_id]).fetchall()
    found = [{"label": l, "phrase": p, "linked": bool(k), "score": round(s, 3), "esco_label": e or None}
             for l, p, k, s, e in rows]
    return {**dict(zip(POSTING_COLS, row)), "found": found}
