from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pymupdf as fitz

from app.db.qdrant_service import QdrantService
from app.services.chunk_service import build_resume_chunks, chunk_text
from app.services.pdf_service import extract_text
from app.services.retrieval_service import RetrievalService

SAMPLE_RESUME_TEXT = """
ALEX RIVERA
alex@example.com | github.com/alexrivera

SUMMARY
Backend engineer specializing in distributed APIs and RAG systems.

EXPERIENCE
Senior Backend Engineer — Northstar Cloud (2022 - Present)
- Designed FastAPI microservices handling 4M+ daily API requests with p99 under 85ms.
- Built a retrieval-augmented support search service reducing resolution time by 34%.
- Automated Docker and GitHub Actions CI/CD pipelines across 12 services.

Software Engineer — BrightLedger (2020 - 2022)
- Migrated reporting queries to indexed PostgreSQL schemas, cutting runtime by 52%.
- Built React dashboards for internal risk teams.

PROJECTS
DocPulse RAG
- Implemented grounded Q&A with Qdrant and deterministic evaluation tests.

EDUCATION
B.S. in Computer Science — University of Washington (2016 - 2020)
""".strip()


def test_section_aware_and_contextual_header_injection():
    records = build_resume_chunks(SAMPLE_RESUME_TEXT)
    assert len(records) >= 6

    exp_northstar = [
        r for r in records
        if r["section"] == "Experience" and "Northstar Cloud" in (r["role_header"] or "")
    ]
    # 3 bullets grouped into granular child chunks (max 2 bullets per child)
    assert len(exp_northstar) == 2

    for rec in exp_northstar:
        assert rec["text"].startswith("[Section: Experience | Role: Senior Backend Engineer — Northstar Cloud (2022 - Present)]")
        # Both children share the same full parent block containing all 3 bullets
        assert rec["parent_id"] == exp_northstar[0]["parent_id"]
        assert "4M+ daily API requests" in rec["parent_text"]
        assert "CI/CD pipelines across 12 services" in rec["parent_text"]

    # Separate role gets its own parent_id
    exp_bright = [
        r for r in records
        if r["section"] == "Experience" and "BrightLedger" in (r["role_header"] or "")
    ]
    assert len(exp_bright) == 1
    assert exp_bright[0]["parent_id"] != exp_northstar[0]["parent_id"]

    # chunk_text helper returns contextualized child strings
    plain_chunks = chunk_text(SAMPLE_RESUME_TEXT)
    assert plain_chunks == [r["text"] for r in records]


def test_parent_child_retrieval_deduplicates_same_role_and_returns_parent_text():
    rs = RetrievalService()
    parent_full = (
        "[Section: Experience | Role: Senior Backend Engineer — Northstar Cloud (2022 - Present)]\n"
        "- Bullet 1\n- Bullet 2\n- Bullet 3"
    )
    other_parent = (
        "[Section: Projects | Role: DocPulse RAG]\n"
        "- Built grounded Q&A"
    )

    child_hit_1 = SimpleNamespace(
        score=0.92,
        payload={
            "text": "[Section: Experience | Role: ...]\n- Bullet 1",
            "raw_text": "- Bullet 1",
            "parent_id": "experience-2",
            "parent_text": parent_full,
            "section": "Experience",
            "role_header": "Senior Backend Engineer — Northstar Cloud (2022 - Present)",
            "source": "alex.pdf",
            "doc_id": "doc-1",
        },
    )
    child_hit_2 = SimpleNamespace(
        score=0.88,
        payload={
            "text": "[Section: Experience | Role: ...]\n- Bullet 3",
            "raw_text": "- Bullet 3",
            "parent_id": "experience-2",
            "parent_text": parent_full,
            "section": "Experience",
            "role_header": "Senior Backend Engineer — Northstar Cloud (2022 - Present)",
            "source": "alex.pdf",
            "doc_id": "doc-1",
        },
    )
    child_hit_3 = SimpleNamespace(
        score=0.81,
        payload={
            "text": other_parent,
            "raw_text": "- Built grounded Q&A",
            "parent_id": "projects-4",
            "parent_text": other_parent,
            "section": "Projects",
            "role_header": "DocPulse RAG",
            "source": "alex.pdf",
            "doc_id": "doc-1",
        },
    )

    with patch("app.services.retrieval_service.embedding_service") as emb, \
         patch("app.services.retrieval_service.qdrant_service") as mock_qd:
        emb.embed_chunks.return_value = [[0.2] * 384]
        mock_qd.search.return_value = [child_hit_1, child_hit_2, child_hit_3]

        results = rs.retrieve("What did Alex build at Northstar?", top_k=5, doc_id="doc-1")
        assert len(results) == 2
        assert results[0]["text"] == parent_full
        assert results[0]["score"] == 0.92
        assert results[0]["matched_snippet"] == "- Bullet 1"
        assert results[1]["section"] == "Projects"


def test_pdf_service_separates_pages_cleanly(tmp_path):
    pdf_file = tmp_path / "multipage.pdf"
    doc = fitz.open()
    p1 = doc.new_page()
    p1.insert_text((72, 72), "Page one heading")
    p2 = doc.new_page()
    p2.insert_text((72, 72), "Page two heading")
    doc.save(str(pdf_file))
    doc.close()

    text, pages = extract_text(str(pdf_file))
    assert pages == 2
    assert "Page one heading\n\nPage two heading" == text


def test_qdrant_insert_persists_parent_child_payload():
    qs = QdrantService.__new__(QdrantService)
    qs.client = MagicMock()
    records = build_resume_chunks(SAMPLE_RESUME_TEXT)
    embeddings = [[0.1] * 384 for _ in records]

    qs.insert_document(embeddings, records, "alex.pdf", doc_id="doc-xyz", full_text=SAMPLE_RESUME_TEXT)
    qs.client.upsert.assert_called_once()
    points = qs.client.upsert.call_args.kwargs["points"]
    assert len(points) == len(records)
    assert points[0].payload["full_text"] == SAMPLE_RESUME_TEXT
    assert points[0].payload["parent_id"] == records[0]["parent_id"]
    assert points[0].payload["parent_text"] == records[0]["parent_text"]
