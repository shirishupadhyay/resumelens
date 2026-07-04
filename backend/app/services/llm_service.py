from huggingface_hub import InferenceClient

from app.core.config import (
    LLM_API_KEY,
    LLM_MODEL
)


class LLMService:

    def __init__(self):

        self.client = InferenceClient(
            api_key=LLM_API_KEY
        )

    def generate(self, prompt: str):

        response = self.client.chat_completion(
            model=LLM_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            max_tokens=300,
            temperature=0.2,
        )

        return response.choices[0].message.content


llm_service = LLMService()
