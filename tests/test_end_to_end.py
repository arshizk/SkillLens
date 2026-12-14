"""End-to-end: 20 postings go into the database and come back out through every API endpoint,
plus the live extractor, input limits and the rate limit."""
import json

import pytest

pytest.importorskip("fastapi", exc_type=ImportError)
pytest.importorskip("httpx", exc_type=ImportError)

from fastapi.testclient import TestClient  # noqa: E402

from skilllens import api, store  # noqa: E402
from skilllens.data import Sentence, load_skillspan  # noqa: E402
from skilllens.extract.dictionary import DictionaryExtractor  # noqa: E402
from skilllens.schemas import Span  # noqa: E402

SERIES = ["2210"] * 10 + ["1560", "1515", "1530", "1550"] * 2 + ["0801", "0343"]
SKILLS = [("Knowledge", "Python", "python"), ("Knowledge", "statistics", "statistics"),
          ("Skill", "communicate with others", "communicate with stakeholders"),
          ("Knowledge", "cyber security", "cybersecurity")]


def make_postings(n=20):
    out = []
    for i in range(n):
        spans = [{"label": lab, "text": ph, "norm": ph, "esco_label": esco, "score": 0.9}
                 for k, (lab, esco, ph) in enumerate(SKILLS) if (i + k) % (k + 1) == 0]
        out.append({"usajobs_id": str(1000 + i), "title": f"Job {i}", "job_series": SERIES[i],
                    "posted": f"2026-11-{10 + i:02d}", "spans": spans})
    return out


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db = tmp_path / "e2e.sqlite"
    con = store.connect(db, read_only=False)
    counts = store.build(con, make_postings(), tau=0.75)
    con.close()
    assert counts["postings"] == 20
    train = [Sentence(["You", "know", "Python", "and", "statistics", "."],
                      [Span(2, 3, "Knowledge"), Span(4, 5, "Knowledge")], "toy")]
    monkeypatch.setattr(api, "baseline", lambda: DictionaryExtractor(min_precision=0.2).fit(train))
    monkeypatch.setenv("SKILLLENS_DB", str(db))
    monkeypatch.setenv("SKILLLENS_RATE_LIMIT", "0")
    api._hits.clear()
    return TestClient(api.app)


def test_twenty_postings_through_every_endpoint(client):
    assert client.get("/health").json()["database"] is True
    assert client.get("/summary").json()["postings"] == 20
    top = client.get("/skills/top", params={"n": 10}).json()
    assert top[0]["skill"] == "Python" and top[0]["postings"] == 20
    it = client.get("/skills/top", params={"group": api.GROUPS[0]}).json()
    assert it and all(0 < r["share"] <= 1 for r in it)
    assert client.get("/skills/search", params={"q": "stat"}).json()[0]["skill"] == "statistics"
    detail = client.get("/skills/statistics").json()
    assert detail["phrases"] == [{"phrase": "statistics", "mentions": 10}] and len(detail["postings"]) == 10


def test_extract_live(client):
    r = client.post("/extract", json={"text": "Strong Python and statistics skills required."})
    assert r.status_code == 200
    assert [s["text"] for s in r.json()["spans"]] == ["Python", "statistics"]


def test_input_limits(client):
    assert client.post("/extract", json={"text": ""}).status_code == 422
    assert client.post("/extract", json={"text": "x" * 20001}).status_code == 422
    assert client.get("/skills/top", params={"n": 1000}).status_code == 422
    assert client.get("/skills/search", params={"q": "a"}).status_code == 422


def test_rate_limit(client, monkeypatch):
    monkeypatch.setenv("SKILLLENS_RATE_LIMIT", "3")
    codes = [client.get("/summary").status_code for _ in range(5)]
    assert codes == [200, 200, 200, 429, 429]
    assert client.get("/health").status_code == 200  # health checks are never limited


def test_missing_database_gives_503(tmp_path, monkeypatch):
    monkeypatch.setenv("SKILLLENS_DB", str(tmp_path / "none.sqlite"))
    monkeypatch.setenv("SKILLLENS_RATE_LIMIT", "0")
    c = TestClient(api.app)
    assert c.get("/health").json()["database"] is False
    assert c.get("/summary").status_code == 503


def test_skillspan_loader(tmp_path):
    rows = [{"tokens": ["Use", "Python"], "tags_skill": ["B", "I"], "tags_knowledge": ["O", "B"], "source": "x"}]
    (tmp_path / "dev.json").write_text("\n".join(json.dumps(r) for r in rows) + "\n\n", encoding="utf-8")
    s = load_skillspan("dev", tmp_path)
    assert s[0].gold == [Span(0, 2, "Skill"), Span(1, 2, "Knowledge")]
