import unittest

from chatbot_core.knowledge_base import KnowledgeBase


class TestKnowledgeBase(unittest.TestCase):
    def setUp(self):
        self.kb = KnowledgeBase()

    def test_loads_curated_conditions(self):
        self.assertGreaterEqual(self.kb.count, 8)
        specialties = self.kb.list_specialties()
        self.assertIn("Neurology", specialties)
        self.assertIn("General Practice", specialties)

    def test_search_matches_relevant_condition(self):
        matches = self.kb.search("I have a throbbing migraine with light sensitivity", limit=2)
        self.assertTrue(matches)
        self.assertEqual(matches[0].condition_id, "migraine_episode")

    def test_lookup_and_specialty_filter(self):
        item = self.kb.get_by_id("sleep_hygiene")
        self.assertIsNotNone(item)
        self.assertEqual(item.specialty, "Sleep Medicine")
        neuro = self.kb.filter_by_specialty("Neurology")
        self.assertGreaterEqual(len(neuro), 2)


if __name__ == "__main__":
    unittest.main()
