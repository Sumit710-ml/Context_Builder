from fastapi.testclient import TestClient

from context_assembler.api import app
from context_assembler.explain import build_decisions
from context_assembler.models import ContextItem, SourceType

client = TestClient(app)


def make_item(score=0.5, tokens=10, truncated=False):
    item = ContextItem(SourceType.DOCS, "some text", score=score, tokens=tokens)
    if truncated:
        item.metadata["truncated"] = True
    return item


def test_kept_item_is_marked_kept():
    rows = build_decisions([make_item()], [])
    assert rows[0]["status"] == "kept"


def test_truncated_item_is_marked_truncated():
    rows = build_decisions([make_item(truncated=True)], [])
    assert rows[0]["status"] == "truncated"


def test_dropped_item_gets_a_reason():
    rows = build_decisions([], [make_item()])
    assert rows[0]["status"] == "dropped"
    assert "budget" in rows[0]["reason"]


def test_zero_score_has_its_own_reason():
    rows = build_decisions([], [make_item(score=0.0)])
    assert "score is 0" in rows[0]["reason"]


def test_api_returns_decisions_when_explain_is_on():
    body = {
        "query": "token budget",
        "total_budget": 500,
        "docs": ["token budget guide", "Cooking pasta"],
        "explain": True,
    }
    data = client.post("/assemble/query", json=body).json()
    assert len(data["decisions"]) == data["kept_count"] + data["dropped_count"]


def test_api_has_no_decisions_by_default():
    body = {"query": "token", "total_budget": 500, "docs": ["token guide"]}
    assert client.post("/assemble/query", json=body).json()["decisions"] is None