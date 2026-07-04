from app.prompts.chat_prompt import SYSTEM_PROMPT


def build_prompt(
    question: str,
    retrieved_chunks: list
):

    context = "\n\n".join(
        [
            chunk["text"]
            for chunk in retrieved_chunks
        ]
    )

    prompt = f"""
{SYSTEM_PROMPT}

Context:

{context}

Question:

{question}

Answer:
"""

    return prompt
