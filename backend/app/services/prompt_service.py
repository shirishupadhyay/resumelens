import re
from typing import Optional

from app.prompts.chat_prompt import (
    CHAT_SYSTEM_PROMPT,
    QA_SYSTEM_PROMPT,
    REWRITE_QUERY_PROMPT,
)
from app.services.llm_service import llm_service

SMALL_TALK_KEYWORDS = [
    "hi", "hello", "hey", "yo", "sup",
    "who are you", "what are you", "what can you do", "help",
    "thanks", "thank you", "bye", "goodbye",
]

FOLLOWUP_CUE_RE = re.compile(
    r"\b(?:it|its|that|this|those|these|them|they|there|same|above|earlier|previous|more|elaborate|expand|rewrite|rephrase|first|second|third|last|one)\b",
    re.IGNORECASE,
)


def is_small_talk(question: str) -> bool:
    """Cheap heuristic: short message matching a greeting/meta pattern,
    with no resume-specific intent."""
    q = question.lower().strip()
    if len(q.split()) <= 4 and any(q == kw or q.startswith(kw) for kw in SMALL_TALK_KEYWORDS):
        return True
    return False


def format_history(history: Optional[list[dict]], max_turns: int = 6) -> str:
    """Format the most recent conversation turns concisely for prompts."""
    if not history:
        return "None"
    recent = history[-max_turns:]
    lines = []
    for turn in recent:
        role = "User" if turn.get("role") == "user" else "Assistant"
        content = (turn.get("content") or "").strip()
        if content:
            lines.append(f"{role}: {content[:500]}")
    return "\n".join(lines) if lines else "None"


def needs_query_rewrite(question: str, history: Optional[list[dict]]) -> bool:
    """Return True only when history exists and the question looks context-dependent."""
    if not history:
        return False
    stripped = (question or "").strip()
    if not stripped or is_small_talk(stripped):
        return False
    if FOLLOWUP_CUE_RE.search(stripped):
        return True
    return len(stripped.split()) <= 4


def rewrite_followup_query(question: str, history: Optional[list[dict]]) -> str:
    """Rewrite a context-dependent follow-up question into a standalone search query."""
    if not needs_query_rewrite(question, history):
        return question

    prompt = REWRITE_QUERY_PROMPT.format(
        history_context=format_history(history, max_turns=6),
        question=question,
    )
    try:
        rewritten = llm_service.generate(prompt, max_tokens=96, temperature=0.0)
    except Exception:
        return question

    cleaned = re.sub(r"<think>.*?</think>", "", rewritten or "", flags=re.DOTALL).strip()
    cleaned = cleaned.strip("\"'` \n")
    if not cleaned or len(cleaned) > 300:
        return question
    return cleaned


def build_prompt(
    question: str,
    retrieved_chunks: list,
    history: Optional[list[dict]] = None,
) -> str:
    """Build the final prompt sent to the LLM with retrieved chunks and recent history."""
    if is_small_talk(question):
        return CHAT_SYSTEM_PROMPT.format(question=question)

    context = "\n\n".join(chunk["text"] for chunk in retrieved_chunks)
    return QA_SYSTEM_PROMPT.format(
        history_context=format_history(history, max_turns=6),
        resume_context=context,
        question=question,
    )
