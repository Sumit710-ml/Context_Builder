from fastapi.testclient import TestClient

from context_assembler.api import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_assemble_returns_prompt():
    body = {
        "items": [
            {"source": "memory", "text": "User likes Python", "score": 0.8},
            {"source": "docs", "text": "Budgets split tokens", "score": 0.9},
        ],
        "total_budget": 500,
    }
    r = client.post("/assemble", json=body)
    assert r.status_code == 200
    data = r.json()
    assert "## DOCS" in data["prompt"]
    assert data["kept_count"] == 2
    assert data["dropped_count"] == 0


def test_bad_source_is_rejected():
    body = {"items": [{"source": "banana", "text": "x"}], "total_budget": 100}
    assert client.post("/assemble", json=body).status_code == 422

def test_query_endpoint_scores_and_assembles():
    body = {
        "query": "token budget",
        "total_budget": 500,
        "system": ["You are helpful."],
        "docs": ["A token budget limits tokens", "Cooking pasta"],
        "memory": ["User asked about budget"],
    }
    r = client.post("/assemble/query", json=body)
    assert r.status_code == 200
    data = r.json()
    assert "## SYSTEM" in data["prompt"]
    assert data["kept_count"] == 4


def test_query_endpoint_drops_low_relevance_when_tight():
    body = {
        "query": "token budget",
        "total_budget": 20,
        "docs": ["token budget " * 6, "Cooking pasta tonight please"],
    }
    r = client.post("/assemble/query", json=body)
    assert r.status_code == 200
    assert r.json()["dropped_count"] >= 1
    assert "Cooking" not in r.json()["prompt"]

def test_truncate_flag_keeps_a_shortened_item():
    body = {
        "query": "alpha",
        "total_budget": 200,
        "docs": ["alpha beta gamma delta " * 100],
        "truncate": True,
    }
    data = client.post("/assemble/query", json=body).json()
    assert data["kept_count"] == 1
    assert data["used_tokens"] <= 200