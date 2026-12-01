"""API tests that run offline: the vector store is replaced with a fake."""
from types import SimpleNamespace

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("langgraph")
pytest.importorskip("langchain_chroma")
pytest.importorskip("langchain_huggingface")

from fastapi.testclient import TestClient  # noqa: E402

import app.agent as agent  # noqa: E402
from app.main import app  # noqa: E402


class FakeRAG:
    def search(self, query, related_terms=None, k=3):
        return [SimpleNamespace(page_content="To improve SEO, focus on keyword research.")]


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(agent, "_rag", FakeRAG())
    monkeypatch.setattr(agent, "client", None)
    return TestClient(app)


def test_index_served(client):
    assert client.get("/").status_code == 200


def test_run_agent_returns_expansion_and_sources(client):
    res = client.post("/run-agent", json={"query": "How to improve SEO?"})
    assert res.status_code == 200
    body = res.json()
    assert "Content Marketing" in body["related_concepts"]
    assert body["source_docs"] == ["To improve SEO, focus on keyword research."]
    assert "simulated response" in body["answer"]


def test_run_agent_validates_body(client):
    assert client.post("/run-agent", json={}).status_code == 422
