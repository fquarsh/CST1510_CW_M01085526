from __future__ import annotations

from dataclasses import dataclass
from typing import List, Dict, Optional


@dataclass
class AIMessage:
    role: str
    content: str


class AIAssistant:
    """Small wrapper around OpenAI Chat Completions.

    If no API key is configured, it returns a helpful offline message.
    """

    def __init__(self, api_key: str | None, model: str = "gpt-4o-mini"):
        self._api_key = api_key
        self._model = model
        self._client = None

    def _get_client(self):
        if self._client is not None:
            return self._client
        if not self._api_key:
            return None
        try:
            from openai import OpenAI  # type: ignore

            self._client = OpenAI(api_key=self._api_key)
            return self._client
        except Exception:
            return None

    def chat(self, messages: List[Dict[str, str]], *, temperature: float = 0.2) -> str:
        client = self._get_client()
        if client is None:
            return (
                "AI is not configured. Add OPENAI_API_KEY to .streamlit/secrets.toml "
                "to enable the assistant."
            )

        resp = client.chat.completions.create(
            model=self._model,
            messages=messages,
            temperature=temperature,
        )
        return resp.choices[0].message.content
