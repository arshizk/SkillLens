from skilllens.errors import classify_sentence, error_counts, paired_bootstrap
from skilllens.schemas import Span


def outcomes(pred, gold):
    return [o for o, _, _ in classify_sentence(pred, gold)]


def test_each_outcome():
    gold = [Span(0, 2, "Skill"), Span(3, 6, "Skill"), Span(7, 8, "Knowledge"), Span(10, 11, "Knowledge")]
    pred = [Span(0, 2, "Skill"), Span(3, 5, "Skill"), Span(7, 8, "Skill"), Span(12, 13, "Skill")]
    assert outcomes(pred, gold) == ["correct", "boundary:too_short", "wrong_label", "missed", "spurious"]


def test_boundary_types():
    g = [Span(2, 5, "Skill")]
    assert outcomes([Span(1, 6, "Skill")], g) == ["boundary:too_long"]
    assert outcomes([Span(3, 7, "Skill")], g) == ["boundary:shifted"]


def test_error_counts_add_up():
    golds = [[Span(0, 2, "Skill")], [Span(1, 3, "Knowledge")], []]
    preds = [[Span(0, 3, "Skill")], [], [Span(0, 1, "Knowledge")]]
    c = error_counts(preds, golds)
    assert (c["gold"], c["boundary"], c["boundary:too_long"], c["missed"], c["spurious"]) == (2, 1, 1, 1, 1)
    assert c["correct"] + c["boundary"] + c["wrong_label"] + c["missed"] == c["gold"]


def test_paired_bootstrap_identical_models():
    golds = [[Span(0, 1, "Skill")]] * 20
    r = paired_bootstrap(golds, golds, golds, n=200)
    assert r["diff"] == 0 and r["p_value"] == 1.0


def test_paired_bootstrap_clear_winner():
    golds = [[Span(0, 1, "Skill")]] * 50
    empty = [[] for _ in golds]
    r = paired_bootstrap(golds, empty, golds, n=500)
    assert r["diff"] == 1.0 and r["ci_low"] > 0 and r["p_value"] < 0.01


def test_nested_knowledge_inside_skill_is_missed_not_wrong_label():
    gold = [Span(0, 6, "Skill"), Span(3, 5, "Knowledge")]
    pred = [Span(0, 6, "Skill")]
    assert outcomes(pred, gold) == ["correct", "missed"]
