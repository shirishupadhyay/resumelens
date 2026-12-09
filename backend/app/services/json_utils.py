import json
import re


def parse_llm_json(raw_output: str) -> dict:
    """Parse JSON from an LLM response, stripping optional think tags or markdown fences."""
    cleaned = (raw_output or "").strip()
    cleaned = re.sub(r"<think>.*?</think>", "", cleaned, flags=re.DOTALL).strip()

    fence_match = re.search(r"```(?:json)?\s*(.*?)\s*```", cleaned, flags=re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1).strip()

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"LLM returned invalid JSON: {exc}\nRaw output: {cleaned[:500]}"
        ) from exc

    if not isinstance(parsed, dict):
        raise ValueError("LLM returned JSON that is not an object.")

    return parsed
