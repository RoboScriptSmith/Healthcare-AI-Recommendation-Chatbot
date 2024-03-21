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


    @staticmethod
    def build_offline_response(
        user_query: str,
        triage: TriageResult,
        conditions: Sequence[ConditionMatch],
    ) -> str:
        """Generate deterministic structured recommendations when Gemini API is unavailable."""
        lines = [
            f"**Assessment Tier:** `{triage.urgency.value.upper()}`",
            f"**Recommended Specialty:** {triage.recommended_specialty}",
        ]
        if triage.rationale:
            lines.append(f"**Summary:** {triage.rationale}")

        if conditions:
            lines.append("\n**Relevant Wellness Guidance:**")
            for match in conditions:
                lines.append(f"- **{match.title}** ({match.specialty})")
                for step in match.self_care_steps[:3]:
                    lines.append(f"  - {step}")
                if match.seek_care_when:
                    lines.append(f"  - *See a doctor if:* {match.seek_care_when[0]}")
        else:
            lines.append(
                "\n**General Guidance:** Maintain hydration, track symptom duration/severity, "
                "and schedule a consultation with a licensed clinician if symptoms persist."
            )

        return "\n".join(lines)

    def generate(
        self,
        prompt: str,
        user_query: str,
        triage: TriageResult,
        conditions: Sequence[ConditionMatch],
    ) -> tuple[str, str]:
        """Return `(response_text, model_identifier)` using Gemini or offline fallback."""
        model = self._ensure_model()
        if model is None:
            return self.build_offline_response(user_query, triage, conditions), "offline-fallback"
        try:
            response = model.generate_content(prompt)
            text = getattr(response, "text", "") or ""
            if text.strip():
                return text.strip(), self.model_name
        except Exception:
            pass
        return self.build_offline_response(user_query, triage, conditions), "offline-fallback"

    def stream_chunks(
        self,
        prompt: str,
        user_query: str,
        triage: TriageResult,
        conditions: Sequence[ConditionMatch],
    ) -> Iterator[str]:
        """Yield response text incrementally for Streamlit UI streaming."""
        text, _ = self.generate(prompt, user_query, triage, conditions)
        for paragraph in text.split("\n\n"):
            if paragraph.strip():
                yield paragraph + "\n\n"
