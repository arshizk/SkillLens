from skilllens.schemas import Span
from skilllens.text import highlight_html, spans_to_dicts, tokenize


def test_tokenize_keeps_tech_names():
    assert tokenize("Use C++, C# and .NET; manage AWS-based ETL (Spark).") == [
        "Use", "C++", ",", "C#", "and", ".NET", ";", "manage", "AWS-based", "ETL", "(", "Spark", ")", "."]


def test_highlight_and_dicts():
    toks = tokenize("Build data pipelines in Python <now>")
    spans = [Span(0, 3, "Skill"), Span(4, 5, "Knowledge")]
    out = highlight_html(toks, spans)
    assert "<mark class='skill'>Build data pipelines</mark>" in out
    assert "<mark class='knowledge'>Python</mark>" in out and "&lt;" in out
    assert spans_to_dicts(toks, spans)[1] == {"text": "Python", "label": "Knowledge", "start": 4, "end": 5}
