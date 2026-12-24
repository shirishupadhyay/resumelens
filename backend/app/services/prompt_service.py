from app.prompts.chat_prompt import QA_SYSTEM_PROMPT, IMPROVE_SYSTEM_PROMPT, CHAT_SYSTEM_PROMPT

REVIEW_KEYWORDS = [
    "review", "score", "rate", "critique", "improve", "improvement",
    "feedback", "suggestions", "how good is", "analyze", "analysis",
    "rewrite", "strengthen", "weaknesses", "what's wrong with"
]
SMALL_TALK_KEYWORDS = [
    "hi", "hello", "hey", "yo", "sup",
    "who are you", "what are you", "what can you do", "help",
    "thanks", "thank you", "bye", "goodbye",
]

def is_small_talk(question: str) -> bool:
    """Cheap heuristic: short message matching a greeting/meta pattern,
    with no resume-specific intent."""
    q = question.lower().strip()
    if len(q.split()) <= 4 and any(q == kw or q.startswith(kw) for kw in SMALL_TALK_KEYWORDS):
        return True
    return False


def is_review_request(question: str) -> bool:
    """Cheap keyword heuristic to route between QA and review prompts."""
    q = question.lower()
    return any(kw in q for kw in REVIEW_KEYWORDS)


def build_prompt(question: str, retrieved_chunks: list) -> str:
    """
    Builds the final prompt sent to the LLM, routing between the
    conversational QA prompt and the structured review prompt based
    on the user's actual question.
    """
    if is_small_talk(question):
        return CHAT_SYSTEM_PROMPT.format(question=question)
        
    context = "\n\n".join(chunk["text"] for chunk in retrieved_chunks)

    if is_review_request(question):
        # kb_context left empty here unless you're separately retrieving
        # best-practice guidance chunks — pass that in if you have it.
        return IMPROVE_SYSTEM_PROMPT.format(
            rubric_context="Not precomputed in chat mode.",
            resume_context=context,
            kb_context=""
        )

    return QA_SYSTEM_PROMPT.format(
        resume_context=context,
        question=question
    )
