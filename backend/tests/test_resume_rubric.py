import json
from unittest.mock import patch

from app.services.improve_service import run_resume_improve
from app.services.resume_rubric import evaluate_resume_rubric

STRONG_RESUME = """
ALEX RIVERA
alex.rivera@example.com | github.com/alexrivera | San Francisco, CA

SUMMARY
Backend engineer with 5 years of experience building Python APIs and retrieval-augmented LLM pipelines.

SKILLS
Python, FastAPI, Django, PostgreSQL, MongoDB, Docker, AWS, Kubernetes, Git, CI/CD, RAG, LLM

EXPERIENCE
Backend Engineer — Northstar Cloud (2022 - Present)
- Designed FastAPI microservices handling 4M+ daily API requests with p99 latency under 85ms.
- Built a retrieval-augmented search service using Python and RAG, reducing ticket resolution time by 34%.
- Automated Docker deployments and CI/CD pipelines on AWS, cutting release cycle time by 50%.

Software Engineer — BrightLedger (2020 - 2022)
- Migrated reporting queries to indexed PostgreSQL schemas, improving batch throughput by 52%.
- Deployed Kubernetes services and REST APIs with zero-downtime rollouts.

PROJECTS
- DocPulse RAG: Built grounded Q&A service using FastAPI and LLM evaluation harnesses.

EDUCATION
B.S. in Computer Science — University of Washington (2016 - 2020)
""".strip()

WEAK_RESUME = """
John Doe
Responsible for coding backend things.
Worked on some database stuff and helped with team tasks.
""".strip()

GARBLED_RESUME = """
J a n e  D o e  (cid:12) (cid:45) \ufffd\ufffd
E x p e r i e n c e
Worked on Python and SQL without bullets or dates or email.
""".strip()


def test_rubric_distinguishes_strong_vs_weak_resumes():
    strong = evaluate_resume_rubric(STRONG_RESUME)
    weak = evaluate_resume_rubric(WEAK_RESUME)

    assert strong["overall_score"] >= 85
    assert weak["overall_score"] <= 30
    assert strong["overall_score"] > weak["overall_score"] + 50

    keys = [item["key"] for item in strong["breakdown"]]
    assert keys == ["impact", "structure", "skills", "parseability"]
    assert sum(item["max"] for item in strong["breakdown"]) == 100


def test_parseability_penalizes_garbled_and_unstructured_text():
    clean = evaluate_resume_rubric(STRONG_RESUME)
    garbled = evaluate_resume_rubric(GARBLED_RESUME)

    clean_parse = next(i for i in clean["breakdown"] if i["key"] == "parseability")
    garbled_parse = next(i for i in garbled["breakdown"] if i["key"] == "parseability")

    assert clean_parse["score"] >= 22
    assert garbled_parse["score"] < clean_parse["score"]
    assert len(garbled["metrics"]["parseability"]["issues"]) >= 2


def test_run_resume_improve_overrides_llm_score_with_rubric():
    with patch("app.services.improve_service.llm_service") as mock_llm:
        # Even if LLM stubbornly returns 82, deterministic rubric wins
        mock_llm.generate.return_value = json.dumps({
            "overall_score": 82,
            "summary": "Needs metrics and better structure.",
            "suggestions": [
                {
                    "section": "Experience",
                    "issue": "Missing quantified impact",
                    "suggestion": "Add concrete percentages or latency numbers",
                    "severity": "high",
                }
            ],
        })
        result = run_resume_improve(WEAK_RESUME)
        expected = evaluate_resume_rubric(WEAK_RESUME)["overall_score"]
        assert result["overall_score"] == expected
        assert result["overall_score"] != 82
        assert len(result["score_breakdown"]) == 4
        _, kwargs = mock_llm.generate.call_args
        assert kwargs.get("max_tokens", 0) >= 2048
        assert kwargs.get("json_mode") is True
