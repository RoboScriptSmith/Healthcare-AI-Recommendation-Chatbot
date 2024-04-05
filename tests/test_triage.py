import unittest

from chatbot_core.models import UrgencyLevel
from chatbot_core.triage import SymptomTriageEngine


class TestSymptomTriageEngine(unittest.TestCase):
    def setUp(self):
        self.engine = SymptomTriageEngine(strict_mode=True)

    def test_emergency_chest_pain_detected(self):
        result = self.engine.assess("I have sudden chest pain and shortness of breath")
        self.assertEqual(result.urgency, UrgencyLevel.EMERGENCY)
        self.assertIn("chest pain", result.matched_red_flags)
        self.assertIsNotNone(result.emergency_action)

    def test_urgent_high_fever_detected(self):
        result = self.engine.assess("My son has had a high fever since yesterday")
        self.assertEqual(result.urgency, UrgencyLevel.URGENT)
        self.assertIn("high fever", result.matched_symptoms)

    def test_routine_specialty_routing(self):
        result = self.engine.assess("Mild headache and migraine aura since morning")
        self.assertEqual(result.urgency, UrgencyLevel.ROUTINE)
        self.assertEqual(result.recommended_specialty, "Neurology")

    def test_general_wellness_defaults_to_self_care(self):
        result = self.engine.assess("How much water should an adult drink daily?")
        self.assertEqual(result.urgency, UrgencyLevel.SELF_CARE)
        self.assertEqual(result.recommended_specialty, "General Practice")


    def test_cannot_breathe_and_crushing_chest_phrases(self):
        res1 = self.engine.assess("I feel crushing chest pressure right now")
        res2 = self.engine.assess("Patient cannot breathe properly")
        self.assertEqual(res1.urgency, UrgencyLevel.EMERGENCY)
        self.assertEqual(res2.urgency, UrgencyLevel.EMERGENCY)


if __name__ == "__main__":
    unittest.main()
