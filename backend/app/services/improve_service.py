from app.prompts.chat_prompt import IMPROVE_SYSTEM_PROMPT
from app.services.json_utils import parse_llm_json
from app.services.llm_service import llm_service

DEFAULT_RESUME_KB = """
- Quantify impact with concrete metrics (latency, throughput, revenue, cost, users, or time saved) rather than listing duties alone.
- Lead experience bullets with strong action verbs and specify scope, architecture, or ownership clearly.
- Keep technical skills organized, accurate, and aligned with projects demonstrated in Experience.
- Avoid vague filler phrases, passive voice, and overly dense multi-line bullets for ATS readability.
""".strip()


def run_resume_improve(resume_text: str, kb_context: str = DEFAULT_RESUME_KB) -> dict:
    """Run a structured resume improvement review and validate the JSON response."""
    prompt = IMPROVE_SYSTEM_PROMPT.format(
        resume_context=resume_text,
        kb_context=kb_context,
    )
    raw_output = llm_service.generate(prompt)
    parsed = parse_llm_json(raw_output)

    score = parsed.get("overall_score", 0)
    try:
        parsed["overall_score"] = max(0, min(100, int(score)))
    except (TypeError, ValueError):
        parsed["overall_score"] = 0

    parsed.setdefault("summary", "")
    if not isinstance(parsed.get("suggestions"), list):
        parsed["suggestions"] = []

    return parsed
