from app.services.skill_extractor import compute_skill_match
from app.services.llm_service import llm_service
from app.services.json_utils import parse_llm_json
from app.prompts.jd_prompt import JD_MATCH_SYSTEM_PROMPT


def run_jd_match(resume_text: str, jd_text: str) -> dict:
    # Step 1: deterministic skill matching (ground truth, not LLM-generated)
    skill_data = compute_skill_match(resume_text, jd_text)

    # Step 2: build the full prompt with resume + JD + precomputed skills
    prompt = JD_MATCH_SYSTEM_PROMPT.format(
        resume_context=resume_text,
        jd_context=jd_text,
        matched_skills=skill_data["matched_skills"],
        missing_skills=skill_data["missing_skills"],
    )

    # Step 3: call the LLM
    raw_output = llm_service.generate(prompt, max_tokens=2500, json_mode=True)

    # Step 4: parse and validate the JSON response
    parsed = parse_llm_json(raw_output)

    # Step 5: never trust the LLM's own arithmetic — override with deterministic values
    parsed["match_score"] = skill_data["match_score"]
    parsed["matched_skills"] = skill_data["matched_skills"]
    parsed["missing_skills"] = skill_data["missing_skills"]

    return parsed
