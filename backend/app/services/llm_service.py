from typing import List, Dict, Any
import requests

from app.config import settings


class LLMService:
    """
    Simple LLM service for grounded clinical summarization.

    MVP provider:
    - Ollama local model

    Later we can add:
    - OpenAI
    - Gemini
    - Anthropic
    - vLLM OpenAI-compatible endpoint
    """

    def __init__(self):
        self.provider = settings.LLM_PROVIDER.lower()

    def generate(self, prompt: str) -> str:
        if self.provider == "ollama":
            return self._generate_with_ollama(prompt)

        raise ValueError(f"Unsupported LLM provider: {self.provider}")

    def _generate_with_ollama(self, prompt: str) -> str:
        url = f"{settings.OLLAMA_BASE_URL}/api/generate"

        payload = {
            "model": settings.OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.2,
                "top_p": 0.9
            }
        }

        response = requests.post(url, json=payload, timeout=180)

        if response.status_code != 200:
            raise RuntimeError(
                f"Ollama request failed: {response.status_code} - {response.text}"
            )

        data = response.json()
        return data.get("response", "").strip()

    def health_check(self) -> Dict[str, Any]:
        return {
            "provider": self.provider,
            "ollama_base_url": settings.OLLAMA_BASE_URL,
            "ollama_model": settings.OLLAMA_MODEL
        }