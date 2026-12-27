import unittest
from project_ai.data import JsonRepository
from project_ai.recommender import recommendations


class ProjectAiTests(unittest.TestCase):
    def test_empty_state_does_not_claim_sample_game_data(self):
        from project_ai.data import DEFAULT_STATE
        self.assertEqual(DEFAULT_STATE["buildings"], [])
        self.assertEqual(DEFAULT_STATE["upgrades"], [])
        self.assertFalse(DEFAULT_STATE["has_user_data"])

    def test_recommendations_only_include_affordable_user_items(self):
        state = {"balance": 600, "missile_count": 0, "missile_target": 0, "missile_price": 500,
                 "buildings": [{"name": "يدوي", "price": 500, "income_per_minute": 20, "priority": 1},
                               {"name": "غير متاح", "price": 900, "income_per_minute": 50, "priority": 2}],
                 "upgrades": []}
        self.assertEqual([x["name"] for x in recommendations(state)], ["يدوي"])

    def test_missile_suggestions_respect_budget_and_target(self):
        state = {"balance": 1000, "missile_count": 1, "missile_target": 5, "missile_price": 400, "buildings": [], "upgrades": []}
        suggestion = recommendations(state)[0]
        self.assertEqual(suggestion["name"], "صواريخ دفاعية × 2")
        self.assertEqual(suggestion["price"], 800)

    def test_lists_validate_before_persistence(self):
        repo = JsonRepository(path="/tmp/project-ai-test-state.json")
        merged = repo.validate_and_merge({"buildings": [{"name": "مبنى", "price": 10, "priority": 1, "income_per_minute": 2}]})
        self.assertEqual(merged["buildings"][0]["name"], "مبنى")
        with self.assertRaises(ValueError):
            repo.validate_and_merge({"upgrades": [{"name": "", "price": -1, "priority": 0}]})


if __name__ == "__main__":
    unittest.main()
