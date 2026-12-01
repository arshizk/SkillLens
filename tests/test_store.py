import sqlite3

from skilllens import store
from skilllens.demand import GROUPS


def _s(label, esco, score, norm):
    return {"label": label, "text": norm, "norm": norm, "esco_label": esco, "score": score}


POSTINGS = [
    {"usajobs_id": "1", "title": "IT Specialist", "job_series": "2210", "posted": "2026-11-20",
     "spans": [_s("Knowledge", "Python", 1.0, "python"), _s("Skill", "solve problems", 0.8, "resolve problems"),
               _s("Skill", "solve problems", 0.9, "problem solving")]},
    {"usajobs_id": "2", "title": "Data Scientist", "job_series": "1560", "posted": "2026-11-28",
     "spans": [_s("Knowledge", "Python", 1.0, "python"), _s("Knowledge", "statistics", 1.0, "statistics")]},
    {"usajobs_id": "3", "title": "Engineer", "job_series": "0801", "posted": "2026-11-25",
     "spans": [_s("Knowledge", "mechanical engineering", 0.76, "engineering")]},
    {"usajobs_id": "2", "title": "duplicate", "job_series": "1560", "spans": []},
]


def _db():
    con = sqlite3.connect(":memory:")
    counts = store.build(con, POSTINGS, tau=0.75)
    return con, counts


def test_build_skips_duplicates_and_marks_links():
    con, counts = _db()
    assert counts["postings"] == 3 and counts["mentions"] == 6
    assert counts["linked"] == 5  # one-word "engineering" at 0.76 does not count


def test_top_skills_counts_each_posting_once_and_filters():
    con, _ = _db()
    top = store.top_skills(con)
    assert top[0] == {"skill": "Python", "postings": 2, "share": 2 / 3}
    assert {r["skill"]: r["postings"] for r in top}["solve problems"] == 1
    assert [r["skill"] for r in store.top_skills(con, label="Skill")] == ["solve problems"]
    data = store.top_skills(con, group=GROUPS[1])
    assert {r["skill"] for r in data} == {"Python", "statistics"} and data[0]["share"] == 1.0


def test_detail_search_and_summary():
    con, _ = _db()
    assert [p["usajobs_id"] for p in store.postings_with_skill(con, "Python")] == ["2", "1"]
    assert store.phrases_for_skill(con, "solve problems") == [
        {"phrase": "problem solving", "mentions": 1}, {"phrase": "resolve problems", "mentions": 1}]
    assert store.search_skills(con, "STAT")[0]["skill"] == "statistics"
    info = store.summary(con)
    assert info["postings"] == 3 and info["posted_from"] == "2026-11-20" and info["groups"][GROUPS[2]] == 1


def test_file_database_read_only(tmp_path):
    db = tmp_path / "s.sqlite"
    con = store.connect(db, read_only=False)
    store.build(con, POSTINGS, tau=0.75)
    con.close()
    ro = store.connect(db)
    assert store.count_postings(ro) == 3
    import pytest
    with pytest.raises(sqlite3.OperationalError):
        ro.execute("DELETE FROM postings")


def test_list_and_detail():
    con, _ = _db()
    assert [p["usajobs_id"] for p in store.list_postings(con)] == ["2", "3", "1"]
    assert [p["usajobs_id"] for p in store.list_postings(con, q="data")] == ["2"]
    d = store.posting_detail(con, "1")
    assert d["title"] == "IT Specialist" and d["series_group"] == GROUPS[0]
    assert [(f["label"], f["phrase"], f["esco_label"]) for f in d["found"]] == [
        ("Skill", "problem solving", "solve problems"), ("Skill", "resolve problems", "solve problems"),
        ("Knowledge", "python", "Python")]
    assert store.posting_detail(con, "999") is None
    eng = store.posting_detail(con, "3")["found"][0]
    assert eng["linked"] is False and eng["esco_label"] is None
