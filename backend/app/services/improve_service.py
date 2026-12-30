from app.prompts.chat_prompt import IMPROVE_SYSTEM_PROMPT
from app.services.json_utils import parse_llm_json
from app.services.llm_service import llm_service
from app.services.resume_rubric import evaluate_resume_rubric

DEFAULT_RESUME_KB = """
- Quantify impact with concrete metrics (latency, throughput, revenue, cost, users, or time saved) rather than listing duties alone.
- Lead experience bullets with strong action verbs and specify scope, architecture, or ownership clearly.
- Keep technical skills organized, accurate, and aligned with projects demonstrated in Experience.
- Maintain clean ATS parseability: standard standalone section headings, bulleted accomplishments, parseable date ranges, and single-column text flow.
""".strip()


def _format_rubric_context(rubric: dict) -> str:
    lines = [f"Total deterministic score: {rubric['overall_score']}/100"]
    for item in rubric["breakdown"]:
        lines.append(
            f"- {item['label']}: {item['score']}/{item['max']} ({item['note']})"
        )
    return "\n".join(lines)


def run_resume_improve(resume_text: str, kb_context: str = DEFAULT_RESUME_KB) -> dict:
    """Run deterministic rubric scoring plus LLM-generated improvement suggestions."""
    rubric = evaluate_resume_rubric(resume_text)
    rubric_context = _format_rubric_context(rubric)

    prompt = IMPROVE_SYSTEM_PROMPT.format(
        rubric_context=rubric_context,
        resume_context=resume_text,
        kb_context=kb_context,
    )
    raw_output = llm_service.generate(prompt, max_tokens=3072, json_mode=True)
    parsed = parse_llm_json(raw_output)

    # Never trust LLM score arithmetic — enforce the deterministic rubric values
    parsed["overall_score"] = rubric["overall_score"]
    parsed["score_breakdown"] = rubric["breakdown"]
    parsed["metrics"] = rubric["metrics"]

    parsed.setdefault("summary", "")
    if not isinstance(parsed.get("suggestions"), list):
        parsed["suggestions"] = []

    return parsed
