import unittest

from chatbot_core.models import ChatMessage, ConditionMatch, TriageResult, UrgencyLevel
from chatbot_core.prompts import MedicalPromptBuilder
from chatbot_core.safety import SafetyGuardrails


class TestSafetyAndPrompts(unittest.TestCase):
    def test_prompt_builder_truncates_history_and_includes_triage(self):
        builder = MedicalPromptBuilder(max_history_turns=2)
        history = [
            ChatMessage(role="user", content="msg-1"),
            ChatMessage(role="assistant", content="msg-2"),
            ChatMessage(role="user", content="msg-3"),
        ]
        triage = TriageResult(
            urgency=UrgencyLevel.ROUTINE,
            recommended_specialty="Neurology",
            rationale="Headache symptoms",
        )
        kb = [ConditionMatch(condition_id="tension_headache", title="Tension Headache", specialty="Neurology", score=2.0, self_care_steps=["Hydrate"])]
        prompt = builder.build_prompt("Still have headache", triage, kb, history)
        self.assertNotIn("msg-1", prompt)
        self.assertIn("msg-3", prompt)
        self.assertIn("Neurology", prompt)

    def test_safety_guards_attach_emergency_banner_and_redact_keys(self):
        guards = SafetyGuardrails()
        triage = TriageResult(
            urgency=UrgencyLevel.EMERGENCY,
            recommended_specialty="Cardiology / Emergency Medicine",
            emergency_action="Call emergency services immediately.",
        )
        guarded, notices = guards.apply_response_guards("Please take 500 mg ibuprofen.", triage)
        self.assertIn("URGENT SAFETY NOTICE:", guarded)
        self.assertIn("Disclaimer:", guarded)
        self.assertNotIn("500 mg", guarded)
        self.assertEqual(len(notices), 2)
        self.assertEqual(guards.redact_sensitive("Contact a@b.com AIzaSy1234567890123456789012"), "Contact [REDACTED_EMAIL] [REDACTED_KEY]")


if __name__ == "__main__":
    unittest.main()
