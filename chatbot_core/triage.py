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
