"""Deterministic red-flag and symptom triage engine."""

from typing import Dict, List, Tuple

from chatbot_core.models import TriageResult, UrgencyLevel


EMERGENCY_RED_FLAGS: Dict[str, Tuple[str, str]] = {
    "chest pain": ("Cardiology / Emergency Medicine", "Chest pain can indicate a serious cardiac or pulmonary event."),
    "chest tightness": ("Cardiology / Emergency Medicine", "Chest tightness requires urgent evaluation."),
    "shortness of breath": ("Emergency Medicine / Pulmonology", "Acute breathing difficulty requires immediate assessment."),
    "difficulty breathing": ("Emergency Medicine / Pulmonology", "Airway or respiratory distress is an emergency sign."),
    "can't breathe": ("Emergency Medicine / Pulmonology", "Inability to breathe requires immediate emergency care."),
    "cannot breathe": ("Emergency Medicine / Pulmonology", "Inability to breathe requires immediate emergency care."),
    "crushing chest": ("Cardiology / Emergency Medicine", "Crushing chest pressure requires immediate cardiac evaluation."),
    "slurred speech": ("Emergency Medicine / Neurology", "Possible acute stroke symptom."),
    "facial droop": ("Emergency Medicine / Neurology", "Possible acute stroke symptom."),
    "one-sided weakness": ("Emergency Medicine / Neurology", "Possible neurological emergency."),
    "worst headache": ("Emergency Medicine / Neurology", "Sudden severe headache requires urgent neuroimaging."),
    "severe bleeding": ("Emergency Medicine", "Uncontrolled bleeding requires emergency intervention."),
    "coughing up blood": ("Emergency Medicine / Pulmonology", "Hemoptysis requires urgent clinical assessment."),
    "suicidal": ("Crisis Support / Emergency Psychiatry", "Immediate crisis and mental health support is critical."),
    "self-harm": ("Crisis Support / Emergency Psychiatry", "Immediate crisis and mental health support is critical."),
    "swelling of face": ("Emergency Medicine / Allergy", "Possible anaphylactic airway risk."),
    "throat swelling": ("Emergency Medicine / Allergy", "Possible anaphylactic airway risk."),
}


URGENT_PATTERNS: Dict[str, str] = {
    "high fever": "General Practice / Urgent Care",
    "persistent fever": "General Practice / Urgent Care",
    "severe abdominal pain": "Gastroenterology / Urgent Care",
    "blood in stool": "Gastroenterology",
    "vomiting blood": "Gastroenterology / Urgent Care",
    "fainting": "Cardiology / Urgent Care",
    "blurred vision": "Ophthalmology / Neurology",
    "stiff neck": "Neurology / Urgent Care",
    "rapid heartbeat": "Cardiology",
}

SPECIALTY_KEYWORDS: Dict[str, Tuple[str, ...]] = {
    "Cardiology": ("heart", "palpitation", "blood pressure", "hypertension"),
    "Neurology": ("headache", "migraine", "dizzy", "dizziness", "numbness", "tingling"),
    "Gastroenterology": ("stomach", "acidity", "heartburn", "nausea", "bloating", "diarrhea", "reflux"),
    "Dermatology": ("rash", "itch", "itching", "eczema", "hives", "skin"),
    "Orthopedics & Sports Medicine": ("joint", "knee", "back pain", "sprain", "strain", "ankle"),
    "Pulmonology": ("cough", "wheezing", "asthma", "phlegm"),
    "Sleep Medicine": ("insomnia", "sleep", "snoring"),
    "Allergy & Immunology": ("allergy", "allergies", "pollen", "itchy eyes", "sneezing"),
}



def _normalize_text(text: str) -> str:
    return " ".join((text or "").lower().split())


class SymptomTriageEngine:
    """Rule-based symptom classifier assigning urgency tiers and specialty guidance."""

    def __init__(self, strict_mode: bool = True):
        self.strict_mode = strict_mode

    def assess(self, user_text: str) -> TriageResult:
        """Evaluate user text for emergency red flags, urgent cues, and specialty routing."""
        normalized = _normalize_text(user_text)
        if not normalized:
            return TriageResult(
                urgency=UrgencyLevel.SELF_CARE,
                recommended_specialty="General Practice",
                rationale="No specific symptoms provided.",
            )

        matched_red_flags: List[str] = []
        red_flag_specialties: List[str] = []
        for phrase, (specialty, _reason) in EMERGENCY_RED_FLAGS.items():
            if phrase in normalized:
                matched_red_flags.append(phrase)
                red_flag_specialties.append(specialty)

        if matched_red_flags:
            return TriageResult(
                urgency=UrgencyLevel.EMERGENCY,
                recommended_specialty=red_flag_specialties[0],
                matched_red_flags=matched_red_flags,
                matched_symptoms=matched_red_flags,
                rationale="Emergency warning symptom(s) detected: " + ", ".join(matched_red_flags) + ".",
                emergency_action=(
                    "Please call your local emergency number (such as 911 or 112) or visit the nearest "
                    "emergency department immediately. Do not wait for chatbot advice for acute symptoms."
                ),
            )

        urgent_hits: List[str] = []
        urgent_specialties: List[str] = []
        for phrase, specialty in URGENT_PATTERNS.items():
            if phrase in normalized:
                urgent_hits.append(phrase)
                urgent_specialties.append(specialty)

        if urgent_hits:
            return TriageResult(
                urgency=UrgencyLevel.URGENT,
                recommended_specialty=urgent_specialties[0],
                matched_symptoms=urgent_hits,
                rationale="Urgent clinical cues detected: " + ", ".join(urgent_hits) + ".",
                emergency_action="Seek same-day medical evaluation at an urgent care clinic or physician office.",
            )

        matched_symptoms: List[str] = []
        chosen_specialty = "General Practice"
        for specialty, keywords in SPECIALTY_KEYWORDS.items():
            hits = [kw for kw in keywords if kw in normalized]
            if hits:
                matched_symptoms.extend(hits)
                if chosen_specialty == "General Practice":
                    chosen_specialty = specialty

        urgency = UrgencyLevel.ROUTINE if matched_symptoms else UrgencyLevel.SELF_CARE
        if self.strict_mode and any(term in normalized for term in ("weeks", "chronic", "worsening")):
            urgency = UrgencyLevel.ROUTINE

        return TriageResult(
            urgency=urgency,
            recommended_specialty=chosen_specialty,
            matched_symptoms=sorted(set(matched_symptoms)),
            rationale=(
                f"Matched routine symptom indicators routed to {chosen_specialty}."
                if matched_symptoms
                else "General wellness or mild self-care inquiry."
            ),
        )
