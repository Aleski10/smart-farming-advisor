import unittest

from modules.crop import get_crop, CROP_DATABASE
from modules.planting_advisor import PlantingAdvisor
from tests.helpers import fake_weather


class CropTests(unittest.TestCase):
    def test_lookup_is_case_insensitive(self):
        self.assertEqual(get_crop("MAIZE").name, "Maize")

    def test_unsupported_crop_returns_none(self):
        self.assertIsNone(get_crop("banana"))

    def test_temperature_check(self):
        maize = get_crop("maize")
        self.assertIn("too low", maize.check_temperature(5))
        self.assertIn("too high", maize.check_temperature(40))
        self.assertIn("suitable", maize.check_temperature(25))

    def test_database_has_four_crops(self):
        self.assertEqual(len(CROP_DATABASE), 4)


class AdvisorTests(unittest.TestCase):
    def setUp(self):
        self.maize = get_crop("maize")

    def test_normal_week_has_good_window(self):
        window = PlantingAdvisor(self.maize, fake_weather("normal")).best_planting_window()
        self.assertIsNotNone(window)
        self.assertFalse(window["irrigation_only"])

    def test_dry_week_needs_irrigation(self):
        advisor = PlantingAdvisor(self.maize, fake_weather("dry"))
        window = advisor.best_planting_window()
        self.assertTrue(window["irrigation_only"])
        self.assertEqual(advisor.irrigation_advice()["level"], "High")

    def test_stormy_day_is_rated_poor(self):
        days = PlantingAdvisor(self.maize, fake_weather("stormy")).daily_summary()
        self.assertEqual(days[3]["rating"], "Poor")

    def test_hot_days_are_poor(self):
        days = PlantingAdvisor(self.maize, fake_weather("hot")).daily_summary()
        self.assertEqual(days[-1]["rating"], "Poor")

    def test_humid_weather_raises_disease_risk(self):
        risk = PlantingAdvisor(self.maize, fake_weather("humid")).pest_disease_risks()
        self.assertIn("fungal", risk["level"].lower())

    def test_missing_forecast_is_handled(self):
        advice = PlantingAdvisor(self.maize, {"hourly": {}}).generate_advice()
        self.assertIn("incomplete", advice[0].lower())

    def test_advice_is_a_list_of_text(self):
        advice = PlantingAdvisor(self.maize, fake_weather("normal")).generate_advice()
        self.assertTrue(all(isinstance(line, str) for line in advice))
        self.assertGreaterEqual(len(advice), 6)


if __name__ == "__main__":
    unittest.main()
