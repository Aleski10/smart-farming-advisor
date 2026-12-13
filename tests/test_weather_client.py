import unittest
from unittest.mock import patch, MagicMock

import requests

from modules.weather_client import WeatherClient


def fake_response(payload):
    response = MagicMock()
    response.json.return_value = payload
    response.raise_for_status.return_value = None
    return response


class SearchLocationTests(unittest.TestCase):
    def test_invalid_name_never_calls_the_api(self):
        client = WeatherClient()
        with patch("modules.weather_client.requests.get") as get:
            self.assertIsNone(client.search_location("J0s!!"))
            get.assert_not_called()
        self.assertIn("letters", client.last_error)

    def test_finds_nigerian_result(self):
        payload = {"results": [
            {"name": "Kano", "country_code": "GB", "latitude": 1, "longitude": 1},
            {"name": "Kano", "country_code": "NG", "latitude": 12.0, "longitude": 8.5},
        ]}
        with patch("modules.weather_client.requests.get", return_value=fake_response(payload)):
            self.assertEqual(WeatherClient().search_location("Kano")["country_code"], "NG")

    def test_not_found_sets_message(self):
        client = WeatherClient()
        with patch("modules.weather_client.requests.get", return_value=fake_response({})):
            self.assertIsNone(client.search_location("Atlantis"))
        self.assertIn("couldn't find", client.last_error)

    def test_no_internet(self):
        client = WeatherClient()
        with patch("modules.weather_client.requests.get",
                   side_effect=requests.exceptions.ConnectionError()):
            self.assertIsNone(client.search_location("Kano"))
        self.assertIn("internet", client.last_error)

    def test_timeout(self):
        client = WeatherClient()
        with patch("modules.weather_client.requests.get",
                   side_effect=requests.exceptions.Timeout()):
            self.assertIsNone(client.search_location("Kano"))
        self.assertIn("timed out", client.last_error)


class GetWeatherTests(unittest.TestCase):
    def test_empty_forecast_is_rejected(self):
        client = WeatherClient()
        with patch("modules.weather_client.requests.get",
                   return_value=fake_response({"hourly": {}})):
            self.assertIsNone(client.get_weather(9, 8))
        self.assertIn("empty", client.last_error)

    def test_good_forecast_is_returned(self):
        payload = {"hourly": {"time": ["2026-12-10T00:00"], "temperature_2m": [24]}}
        with patch("modules.weather_client.requests.get", return_value=fake_response(payload)):
            self.assertEqual(WeatherClient().get_weather(9, 8), payload)


if __name__ == "__main__":
    unittest.main()
