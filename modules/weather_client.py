import requests

from utils.validators import validate_location_name


class WeatherClient:

    def __init__(self):
        self.geocoding_url = "https://geocoding-api.open-meteo.com/v1/search"
        self.forecast_url = "https://api.open-meteo.com/v1/forecast"
        # Plain-language reason for the last failure, so the app can show it
        self.last_error = None

    def _explain(self, error, what):
        if isinstance(error, requests.exceptions.Timeout):
            return f"The {what} request timed out. Check your connection and try again."
        if isinstance(error, requests.exceptions.ConnectionError):
            return f"Couldn't reach the {what} service. Check your internet connection."
        return f"The {what} service returned an error: {error}"

    def search_location(self, city, country_code="NG"):
        self.last_error = None

        problem = validate_location_name(city)
        if problem:
            self.last_error = problem
            return None

        params = {
            "name": city.strip(),
            "count": 10,
            "language": "en",
            "format": "json",
        }

        try:
            response = requests.get(self.geocoding_url, params=params, timeout=30)
            response.raise_for_status()
            results = response.json().get("results", [])

            # Find a Nigerian location
            for result in results:
                if result.get("country_code") == country_code:
                    return result

            self.last_error = (
                f"We couldn't find “{city.strip()}” in Nigeria. "
                "Check the spelling or try a nearby town."
            )

        except requests.exceptions.RequestException as error:
            self.last_error = self._explain(error, "location")
            print("Location search error:", error)
        except ValueError:
            self.last_error = "The location service sent an unreadable reply."

        return None

    def get_weather(self, latitude, longitude):
        self.last_error = None

        params = {
            "latitude": latitude,
            "longitude": longitude,
            "hourly": [
                "temperature_2m",
                "precipitation",
                "precipitation_probability",
                "relative_humidity_2m",
                "soil_moisture_0_to_1cm",
                "soil_moisture_9_to_27cm",
                "soil_moisture_27_to_81cm",
            ],
            "forecast_days": 7,
            "timezone": "Africa/Lagos",
        }

        try:
            response = requests.get(self.forecast_url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            if not (data.get("hourly") or {}).get("time"):
                self.last_error = "The forecast came back empty. Try again shortly."
                return None
            return data

        except requests.exceptions.RequestException as error:
            self.last_error = self._explain(error, "weather")
            print("Weather API error:", error)
        except ValueError:
            self.last_error = "The weather service sent an unreadable reply."

        return None
