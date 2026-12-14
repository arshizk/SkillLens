import json

import pytest

pytest.importorskip("fastapi", exc_type=ImportError)
pytest.importorskip("httpx", exc_type=ImportError)

from fastapi.testclient import TestClient  # noqa: E402

from skilllens import api, store  # noqa: E402
from test_store import POSTINGS  # noqa: E402


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db = tmp_path / "test.sqlite"
    con = store.connect(db, read_only=False)
    store.build(con, json.loads(json.dumps(POSTINGS)), tau=0.75)
    con.close()
    monkeypatch.setenv("SKILLLENS_DB", str(db))
    monkeypatch.setenv("SKILLLENS_RATE_LIMIT", "0")
    return TestClient(api.app)


def test_health_and_summary(client):
    assert client.get("/health").json() == {"status": "ok", "database": True}
    assert client.get("/summary").json()["postings"] == 3


def test_top_skills_and_validation(client):
    top = client.get("/skills/top", params={"n": 5}).json()
    assert top[0]["skill"] == "Python" and top[0]["postings"] == 2
    assert client.get("/skills/top", params={"label": "skills"}).status_code == 422
    assert client.get("/skills/top", params={"group": "nope"}).status_code == 422


def test_skill_detail(client):
    body = client.get("/skills/Python").json()
    assert {p["usajobs_id"] for p in body["postings"]} == {"1", "2"}
    assert client.get("/skills/underwater basket weaving").status_code == 404
