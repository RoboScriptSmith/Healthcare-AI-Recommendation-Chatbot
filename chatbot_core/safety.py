"""Input/output safety guardrails and non-diagnostic disclaimers."""

import re
from typing import List, Tuple

from chatbot_core.models import TriageResult, UrgencyLevel


MEDICAL_DISCLAIMER = (
    "Disclaimer: This response provides general health education only and is not a medical "
    "diagnosis or treatment plan. Consult a qualified clinician for personalized medical advice."
)


PRESCRIPTION_DOSAGE_PATTERN = re.compile(
    r"\b(take|prescribe|dosage)\s+\d+\s*(mg|ml|mcg|tablets?)\b", re.IGNORECASE
)
EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
API_KEY_PATTERN = re.compile(r"AIza[0-9A-Za-z_-]{20,}")


class SafetyGuardrails:
    """Validates user prompts, guards responses, and redacts sensitive tokens for logs."""

    @staticmethod
    def validate_query(user_query: str) -> str:
        cleaned = (user_query or "").strip()
        if not cleaned:
            raise ValueError("Please enter a health question or symptom description.")
        if len(cleaned) > 2500:
            raise ValueError("Input exceeds maximum supported length of 2500 characters.")
        return cleaned

    @staticmethod
    def redact_sensitive(text: str) -> str:
        masked = EMAIL_PATTERN.sub("[REDACTED_EMAIL]", text or "")
        return API_KEY_PATTERN.sub("[REDACTED_KEY]", masked)

    def apply_response_guards(
        self, response_text: str, triage: TriageResult
    ) -> Tuple[str, List[str]]:
        notices: List[str] = []
        output = (response_text or "").strip()

        if PRESCRIPTION_DOSAGE_PATTERN.search(output):
            notices.append("Removed specific medication dosage instruction for safety.")
            output = PRESCRIPTION_DOSAGE_PATTERN.sub(
                "consult a licensed clinician or pharmacist for appropriate dosing",
                output,
            )

        if triage.urgency == UrgencyLevel.EMERGENCY and triage.emergency_action:
            banner = f"URGENT SAFETY NOTICE: {triage.emergency_action}"
            if banner not in output:
                output = f"{banner}\n\n{output}".strip()
            notices.append("Emergency escalation guidance attached.")
        elif triage.urgency == UrgencyLevel.URGENT and triage.emergency_action:
            if triage.emergency_action not in output:
                output = f"{output}\n\nCare Timing: {triage.emergency_action}".strip()
            notices.append("Same-day care recommendation attached.")

        if "Disclaimer:" not in output:
            output = f"{output}\n\n---\n{MEDICAL_DISCLAIMER}"

        return output, notices
