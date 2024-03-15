"""Input/output safety guardrails and non-diagnostic disclaimers."""

import re
from typing import List, Tuple

from chatbot_core.models import TriageResult, UrgencyLevel


MEDICAL_DISCLAIMER = (
    "Disclaimer: This response provides general health education only and is not a medical "
    "diagnosis or treatment plan. Consult a qualified clinician for personalized medical advice."
)
