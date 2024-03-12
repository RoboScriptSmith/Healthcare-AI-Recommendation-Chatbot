"""Deterministic red-flag and symptom triage engine."""

from typing import Dict, List, Tuple

from chatbot_core.models import TriageResult, UrgencyLevel


EMERGENCY_RED_FLAGS: Dict[str, Tuple[str, str]] = {
    "chest pain": ("Cardiology / Emergency Medicine", "Chest pain can indicate a serious cardiac or pulmonary event."),
    "chest tightness": ("Cardiology / Emergency Medicine", "Chest tightness requires urgent evaluation."),
    "shortness of breath": ("Emergency Medicine / Pulmonology", "Acute breathing difficulty requires immediate assessment."),
    "difficulty breathing": ("Emergency Medicine / Pulmonology", "Airway or respiratory distress is an emergency sign."),
    "can't breathe": ("Emergency Medicine / Pulmonology", "Inability to breathe requires immediate emergency care."),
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
