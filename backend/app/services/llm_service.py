import httpx
from huggingface_hub import InferenceClient

from app.core.config import (
    GROQ_BASE_URL,
    LLM_API_KEY,
    LLM_MODEL,
    LLM_PROVIDER,
)
from app.core.rate_limit import daily_llm_quota


class LLMService:
    """Wrapper around the configured LLM provider (Groq or Hugging Face)."""

    def __init__(self):
        self.provider = LLM_PROVIDER
        self.model = LLM_MODEL
        self.api_key = LLM_API_KEY
        self.hf_client = (
            InferenceClient(api_key=self.api_key)
            if self.provider == "huggingface"
            else None
        )

    def generate(
        self,
        prompt: str,
        max_tokens: int = 2048,
        temperature: float = 0.2,
        json_mode: bool = False,
    ) -> str:
        """Generate a chat completion for a single prompt."""
        if not self.api_key:
            raise ValueError(f"Missing API key for LLM_PROVIDER={self.provider!r}.")

        daily_llm_quota.check_and_increment()

        messages = [{"role": "user", "content": prompt}]

        if self.provider == "groq":
            return self._generate_groq(
                messages,
                max_tokens=max_tokens,
                temperature=temperature,
                json_mode=json_mode,
            )

        if self.provider == "huggingface":
            response = self.hf_client.chat_completion(
                model=self.model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
            )
            return response.choices[0].message.content

        raise ValueError(f"Unsupported LLM_PROVIDER: {self.provider!r}")

    def _generate_groq(
        self,
        messages: list[dict],
        max_tokens: int,
        temperature: float,
        json_mode: bool = False,
    ) -> str:
        """Call Groq's OpenAI-compatible chat completions endpoint."""
        body = {
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
        }
        if json_mode:
            body["response_format"] = {"type": "json_object"}

        response = httpx.post(
            f"{GROQ_BASE_URL.rstrip('/')}/chat/completions",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json=body,
            timeout=60.0,
        )
        if not response.is_success:
            err_msg = response.text[:300]
            try:
                err_msg = response.json().get("error", {}).get("message") or err_msg
            except Exception:
                pass
            raise httpx.HTTPStatusError(
                f"Groq API error {response.status_code}: {err_msg}",
                request=response.request,
                response=response,
            )
        data = response.json()
        choice = data["choices"][0]
        content = choice["message"]["content"] or ""
        if choice.get("finish_reason") == "length" and json_mode:
            raise ValueError(
                "LLM output hit the token limit before completing JSON. Please retry."
            )
        return content


llm_service = LLMService()
