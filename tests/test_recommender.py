import unittest
from project_ai.recommender import recommendations


class RecommendationTests(unittest.TestCase):
    def test_only_affordable_buildings_are_suggested(self):
        state = {
            "balance": 600,
            "missile_count": 0,
            "missile_target": 0,
            "missile_price": 500,
            "buildings": [
                {"name": "دخل", "price": 500, "income_per_minute": 20, "priority": 1},
                {"name": "غالي", "price": 900, "income_per_minute": 50, "priority": 2},
            ],
            "upgrades": [],
        }
        result = recommendations(state)
        self.assertEqual([item["name"] for item in result], ["دخل"])

    def test_missile_suggestion_obeys_target_and_budget(self):
        state = {"balance": 1000, "missile_count": 1, "missile_target": 5, "missile_price": 400, "buildings": [], "upgrades": []}
        result = recommendations(state)
        self.assertEqual(result[0]["name"], "صواريخ دفاعية × 2")
        self.assertEqual(result[0]["price"], 800)

    def test_no_game_actions_are_performed(self):
        state = {"balance": 100, "missile_count": 0, "missile_target": 0, "missile_price": 20, "buildings": [], "upgrades": []}
        self.assertEqual(recommendations(state), [])


if __name__ == "__main__":
    unittest.main()
