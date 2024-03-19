"""Gemini client adapter with lazy SDK import and streaming/fallback support."""

from typing import Iterator, Optional, Sequence

from chatbot_core.models import ConditionMatch, TriageResult


class GeminiMedicalClient:
    """Wraps google-generativeai with clean fallback when offline or unconfigured."""

    def __init__(self, api_key: str = "", model_name: str = "gemini-1.5-flash", temperature: float = 0.3):
        self.api_key = (api_key or "").strip()
        self.model_name = model_name
        self.temperature = temperature
        self._model = None

    def _ensure_model(self):
        if self._model is not None:
            return self._model
        if not self.api_key or self.api_key.startswith("your_"):
            return None
        try:
            import google.generativeai as genai  # type: ignore

            genai.configure(api_key=self.api_key)
            self._model = genai.GenerativeModel(
                model_name=self.model_name,
                generation_config={"temperature": self.temperature},
            )
            return self._model
        except Exception:
            return None
