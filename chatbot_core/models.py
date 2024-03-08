"""Core domain models for triage, medical knowledge, and chatbot responses."""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional


class UrgencyLevel(str, Enum):
    """Clinical urgency tiers for non-diagnostic symptom routing."""

    EMERGENCY = "emergency"
    URGENT = "urgent"
    ROUTINE = "routine"
    SELF_CARE = "self_care"


@dataclass(frozen=True)
class ConditionMatch:
    """Matched entry from the curated medical guidance knowledge base."""

    condition_id: str
    title: str
    specialty: str
    score: float
    self_care_steps: List[str] = field(default_factory=list)
    seek_care_when: List[str] = field(default_factory=list)


@dataclass(frozen=True)
class TriageResult:
    """Output produced by the deterministic symptom triage engine."""

    urgency: UrgencyLevel
    recommended_specialty: str
    matched_red_flags: List[str] = field(default_factory=list)
    matched_symptoms: List[str] = field(default_factory=list)
    rationale: str = ""
    emergency_action: Optional[str] = None
