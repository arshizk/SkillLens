from skilllens.annotate import load_jsonl, make_sample, save_jsonl, template_sentences
from skilllens.demand import GROUPS
from skilllens.text import locate, phrases_to_spans, tokenize

TEMPLATE = "Customer Service - Works with clients and customers to assess their needs."


def _postings():
    out = []
    for i, series in enumerate(["2210"] * 12 + ["1560"] * 10 + ["0801"] * 6):
        sents = [TEMPLATE] + [f"Posting {i} duty {k}: analyze large data sets using Python and SQL tools." for k in range(14)]
        out.append({"usajobs_id": str(1000 + i), "title": f"Job {i}", "organization": "Agency",
                    "job_series": series, "sentences": sents})
    out.append({"usajobs_id": "9", "title": "Job 0", "job_series": "2210", "sentences": ["Too short."]})
    return out


def test_locate_and_spans():
    toks = tokenize("Analyze large data sets using Python, R, and SQL (Structured Query Language).")
    assert locate(toks, "analyze large data sets") == (0, 4)
    assert locate(toks, "Python.") == (5, 6)
    assert locate(toks, "Python R and SQL") == (5, 11)  # commas inside the sentence are skipped
    assert locate(toks, "Java") is None
    spans, missing = phrases_to_spans(toks, ["analyze large data sets"], ["Python", "SQL", "Excel"])
    assert [(s.start, s.end, s.label) for s in spans] == [(0, 4, "Skill"), (5, 6, "Knowledge"), (10, 11, "Knowledge")]
    assert missing == ["Excel"]


def test_template_and_sample():
    posts = _postings()
    assert TEMPLATE.lower().replace(" - ", " ").rstrip(".") in template_sentences(posts)
    s = make_sample(posts, seed=1)
    assert len(s) == 200 and len({x["usajobs_id"] for x in s}) == 20
    groups = [x["group"] for x in s[::10]]
    assert groups.count(GROUPS[0]) == 8 and groups.count(GROUPS[1]) == 8 and groups.count(GROUPS[2]) == 4
    assert all(x["text"] != TEMPLATE for x in s)
    assert len({x["sid"] for x in s}) == 200
    assert make_sample(posts, seed=1) == s  # same seed, same sample


def test_jsonl_roundtrip(tmp_path):
    rows = [{"sid": "a", "spans": [[0, 2, "Skill"]]}, {"sid": "b", "spans": []}]
    save_jsonl(tmp_path / "g.jsonl", rows)
    assert load_jsonl(tmp_path / "g.jsonl") == rows and load_jsonl(tmp_path / "none.jsonl") == []
