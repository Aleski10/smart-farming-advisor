import unittest
from datetime import date, timedelta

from modules.crop import get_crop
from modules.planting_calendar import PlantingCalendar
from modules.weather_alerts import WeatherAlerts
from tests.helpers import fake_weather


class AlertTests(unittest.TestCase):
    def alerts(self, kind):
        return " | ".join(WeatherAlerts().generate_alerts(fake_weather(kind)))

    def test_heavy_rain_warning(self):
        self.assertIn("HEAVY RAINFALL WARNING", self.alerts("stormy"))

    def test_heatwave_warning(self):
        self.assertIn("HEATWAVE WARNING", self.alerts("hot"))

    def test_dry_spell_warning(self):
        self.assertIn("DRY SPELL WARNING", self.alerts("dry"))

    def test_empty_forecast(self):
        self.assertIn("incomplete", WeatherAlerts().generate_alerts({})[0].lower())

    def test_longest_run_helper(self):
        self.assertEqual(WeatherAlerts._longest_run([0, 1, 1, 0, 1, 1, 1]), (3, 4))
        self.assertEqual(WeatherAlerts._longest_run([0, 0]), (0, 0))


class CalendarTests(unittest.TestCase):
    def setUp(self):
        self.calendar = PlantingCalendar()
        self.maize = get_crop("maize")

    def test_schedule_order_and_dates(self):
        schedule = self.calendar.generate_schedule(self.maize, "2026-01-01")
        names = [item["activity"] for item in schedule]
        self.assertEqual(
            names, ["Planting", "First weeding", "Second weeding", "Estimated harvesting"]
        )
        self.assertEqual(schedule[1]["date"], date(2026, 1, 22))   # +21 days
        self.assertEqual(schedule[-1]["date"], date(2026, 4, 11))  # +100 days

    def test_bad_date_raises(self):
        with self.assertRaises(ValueError):
            self.calendar.generate_schedule(self.maize, "not-a-date")

    def test_reminders_window(self):
        today = date.today()
        plan = {"farmer_name": "A", "location": "Jos", "crop": "maize",
                "planting_date": (today - timedelta(days=21)).isoformat()}
        found = self.calendar.reminders([plan], within_days=7)
        self.assertEqual([r["activity"] for r in found], ["First weeding"])
        self.assertEqual(found[0]["days_left"], 0)

    def test_reminders_skip_bad_plans(self):
        bad = [{"crop": "banana", "planting_date": "2026-01-01"},
               {"crop": "maize", "planting_date": "oops"}, {}]
        self.assertEqual(self.calendar.reminders(bad), [])


if __name__ == "__main__":
    unittest.main()
