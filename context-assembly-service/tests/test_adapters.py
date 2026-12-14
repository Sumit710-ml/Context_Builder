from context_assembler.adapters import build_items, keyword_score
from context_assembler.models import SourceType


def test_full_match_scores_one():
    assert keyword_score("python budget", "a python budget guide") == 1.0


def test_no_match_scores_zero():
    assert keyword_score("python", "java streams") == 0.0


def test_partial_match_is_between():
    score = keyword_score("python budget", "python only")
    assert 0 < score < 1


def test_empty_query_scores_zero():
    assert keyword_score("", "anything") == 0.0


def test_build_items_sets_source_and_score():
    items = build_items(SourceType.DOCS, ["python tips", "java tips"], "python")
    assert len(items) == 2
    assert all(i.source == SourceType.DOCS for i in items)
    assert items[0].score > items[1].score