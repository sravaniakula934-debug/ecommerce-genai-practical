from __future__ import annotations
from src.core.errors import LLMError

class OpenAIChatClient:
    def __init__(self, api_key: str, model: str):
        if not api_key:
            raise LLMError("OPENAI_API_KEY is missing.")
        self.model = model
        try:
            from openai import OpenAI
        except Exception as e:
            raise LLMError("openai package not installed. Install: pip install openai") from e
        self.client = OpenAI(api_key=api_key)

    def chat(self, system: str, user: str) -> str:
        resp = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=0.3,
        )
        return resp.choices[0].message.content or ""
