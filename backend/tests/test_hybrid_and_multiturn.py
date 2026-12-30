from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.core import document_store
from app.main import app
from app.services.prompt_service import needs_query_rewrite, rewrite_followup_query
from app.services.retrieval_service import RetrievalService, score_bm25, tokenize


def test_bm25_rescues_exact_keyword_below_dense_floor():
    rs = RetrievalService()
    document_store._chunks_by_doc_id["doc-hyb"] = [
        {
            "chunk_index": 0,
            "text": "[Section: Experience | Role: Backend Engineer — NoBroker]\n- Built Redis caching layer reducing DB load by 40%.",
            "raw_text": "- Built Redis caching layer reducing DB load by 40%.",
            "parent_id": "experience-1",
            "parent_text": "[Section: Experience | Role: Backend Engineer — NoBroker]\n- Built Redis caching layer reducing DB load by 40%.",
            "section": "Experience",
            "role_header": "Backend Engineer — NoBroker",
            "source": "resume.pdf",
            "doc_id": "doc-hyb",
        },
        {
            "chunk_index": 1,
            "text": "[Section: Education]\n- B.Tech Computer Science, GPA 8.9/10",
            "raw_text": "- B.Tech Computer Science, GPA 8.9/10",
            "parent_id": "education-2",
            "parent_text": "[Section: Education]\n- B.Tech Computer Science, GPA 8.9/10",
            "section": "Education",
            "role_header": None,
            "source": "resume.pdf",
            "doc_id": "doc-hyb",
        },
    ]

    # Simulate dense search returning low similarity (< 0.50) for short literal terms like "Redis"
    low_dense_hit = SimpleNamespace(
        score=0.38,
        payload=document_store._chunks_by_doc_id["doc-hyb"][0],
    )
    high_dense_unrelated = SimpleNamespace(
        score=0.55,
        payload=document_store._chunks_by_doc_id["doc-hyb"][1],
    )

    with patch("app.services.retrieval_service.embedding_service") as emb, \
         patch("app.services.retrieval_service.qdrant_service") as mock_qd:
        emb.embed_chunks.return_value = [[0.1] * 384]
        mock_qd.search.return_value = [high_dense_unrelated, low_dense_hit]

        results = rs.retrieve("Did I use Redis at NoBroker?", top_k=5, doc_id="doc-hyb")
        assert len(results) == 2
        # RRF promotes the exact keyword + dense hit above the dense-only hit
        assert "NoBroker" in results[0]["text"]
        assert results[0]["match_type"] == "keyword"
        assert results[0]["bm25_score"] > 0


def test_similarity_floor_abstains_when_out_of_scope():
    rs = RetrievalService()
    document_store._chunks_by_doc_id["doc-abs"] = [
        {
            "chunk_index": 0,
            "text": "[Section: Skills]\nPython, FastAPI, PostgreSQL, Docker",
            "raw_text": "Python, FastAPI, PostgreSQL, Docker",
            "parent_id": "skills-1",
            "parent_text": "[Section: Skills]\nPython, FastAPI, PostgreSQL, Docker",
            "section": "Skills",
            "role_header": None,
            "source": "resume.pdf",
            "doc_id": "doc-abs",
        }
    ]
    weak_hit = SimpleNamespace(
        score=0.41,
        payload=document_store._chunks_by_doc_id["doc-abs"][0],
    )

    with patch("app.services.retrieval_service.embedding_service") as emb, \
         patch("app.services.retrieval_service.qdrant_service") as mock_qd:
        emb.embed_chunks.return_value = [[0.1] * 384]
        mock_qd.search.return_value = [weak_hit]

        results = rs.retrieve("What is my favorite pizza topping?", top_k=5, doc_id="doc-abs")
        assert results == []

    # Verify /api/chat returns abstention cleanly WITHOUT calling LLM
    client = TestClient(app)
    with patch("app.api.chat.retrieval_service.retrieve", return_value=[]), \
         patch("app.api.chat.llm_service") as mock_llm:
        r = client.post(
            "/api/chat",
            json={"question": "What is my favorite pizza topping?", "doc_id": "doc-abs"},
        )
        assert r.status_code == 200
        body = r.json()
        assert body["abstained"] is True
        assert body["sources"] == []
        mock_llm.generate.assert_not_called()


def test_conditional_query_rewriting_and_multiturn_chat():
    history = [
        {"role": "user", "content": "Tell me about my work at NoBroker."},
        {"role": "assistant", "content": "At NoBroker you built a Redis caching layer."},
    ]

    # Standalone question skips rewrite (0 extra LLM calls)
    assert needs_query_rewrite("What technologies are listed in my Skills section?", history) is False
    # Follow-up question triggers rewrite
    assert needs_query_rewrite("How can I improve that bullet?", history) is True

    with patch("app.services.prompt_service.llm_service") as mock_llm:
        mock_llm.generate.return_value = "<think>ok</think>How can I improve the Redis caching bullet at NoBroker?"
        rewritten = rewrite_followup_query("How can I improve that bullet?", history)
        assert rewritten == "How can I improve the Redis caching bullet at NoBroker?"

    client = TestClient(app)
    with patch("app.api.chat.rewrite_followup_query", return_value="NoBroker Redis bullet") as mock_rw, \
         patch("app.api.chat.retrieval_service.retrieve") as mock_ret, \
         patch("app.api.chat.llm_service") as mock_llm:
        mock_ret.return_value = [
            {
                "score": 0.85,
                "text": "[Section: Experience | Role: NoBroker]\n- Built Redis cache.",
                "source": "resume.pdf",
                "doc_id": "doc-1",
            }
        ]
        mock_llm.generate.return_value = "Add latency and hit-rate metrics to the Redis bullet."

        r = client.post(
            "/api/chat",
            json={
                "question": "How can I improve that bullet?",
                "doc_id": "doc-1",
                "history": history,
            },
        )
        assert r.status_code == 200
        data = r.json()
        assert data["abstained"] is False
        assert data["rewritten_query"] == "NoBroker Redis bullet"
        mock_rw.assert_called_once()
        mock_ret.assert_called_once_with("NoBroker Redis bullet", doc_id="doc-1", filename=None)


def test_bm25_preserves_tech_tokens():
    tokens = tokenize("Built C++ and CI/CD pipelines with Node.js")
    assert "c++" in tokens
    assert "ci/cd" in tokens
    assert "node.js" in tokens
    scores = score_bm25(tokens, [tokens, ["java", "spring"]])
    assert scores[0][0] > scores[1][0] and scores[0][1] >= 3
