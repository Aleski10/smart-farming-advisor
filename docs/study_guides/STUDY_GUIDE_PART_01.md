# Part 1: Weather Data and API Handling

**Name:** ____________________

**Your job in one sentence:** you get the forecast data into the app, and you make sure that when anything
goes wrong (no internet, wrong place, empty reply) the app explains it instead of crashing.

## Your files

| File | What it is |
|---|---|
| `modules/weather_client.py` | The `WeatherClient` class (about 90 lines) |
| `tests/test_weather_client.py` | 7 tests that fake the internet |
| `api_test.py` (original) | The first experiment the team wrote to try the API |

## Where you fit

`app.py → run_assessment()` creates a `WeatherClient`, calls `search_location()` then `get_weather()`.
Everyone else works on the dictionary you return. Nothing else in the app talks to the internet,
except the Gemini call in Part 5.

## Brief concepts you demonstrate

- **Requests + JSON:** `requests.get(...)`, `response.json()`.
- **Exception handling:** network errors, timeouts, bad HTTP status, invalid JSON, invalid location, missing forecast data, failed API request.
- **Regex (uses it):** `validate_location_name` from Part 4 stops bad names before any request.

## Code walkthrough

**`__init__`**: stores the two Open-Meteo URLs (geocoding to turn a name into latitude and longitude,
forecast to get the weather) and `self.last_error = None`. `last_error` is how the class tells the app
*why* something failed, in plain English, without raising an error.

**`_explain(error, what)`**: turns a technical exception into a friendly sentence. `Timeout` means the
server was too slow; `ConnectionError` means no internet; anything else gets the original message.
`what` is "location" or "weather" so the message names the right service.

**`search_location(city, country_code="NG")`**
1. Clears `last_error`.
2. Calls `validate_location_name(city)`. If it returns a message, we store it and return `None`.
   No request is sent, so we do not waste an API call on `J0s!!`.
3. Builds `params`: `name`, `count: 10`, `language`, `format`.
4. `requests.get(url, params=params, timeout=30)`. The **timeout** stops the app waiting forever.
5. `response.raise_for_status()` turns HTTP errors like 404 or 500 into an exception.
6. `response.json().get("results", [])`: `.get` with a default means a missing "results" key gives an empty list, not a crash.
7. Loops through results and returns the first with `country_code == "NG"`. Without this, "Kano" or "Jos" might match a place in another country.
8. If none found, sets a clear "couldn't find ... in Nigeria" message.
9. `except requests.exceptions.RequestException`: catches Timeout, ConnectionError and HTTPError (they are all children of it). `except ValueError`: the server replied with something that is not JSON.
10. Always ends with `return None` on failure. Success returns the location dictionary.

**`get_weather(latitude, longitude)`**: same pattern. The `hourly` list asks for temperature, precipitation,
rain probability, humidity and three soil-moisture depths. `forecast_days: 7`, `timezone: "Africa/Lagos"`
(so the "days" match Nigerian time). After the call it checks `data["hourly"]["time"]` exists. If the list
is empty it sets "The forecast came back empty" and returns `None`: this is the **missing forecast data** case from the brief.

### What the forecast looks like

```python
{"hourly": {"time": ["2026-12-10T00:00", ...],      # 168 entries = 7 days x 24 hours
            "temperature_2m": [21.0, ...],          # degrees C
            "precipitation": [0.0, ...],            # mm in that hour
            "precipitation_probability": [...],     # percent
            "relative_humidity_2m": [...],          # percent
            "soil_moisture_0_to_1cm": [...]}}       # m3/m3
```

## Design decision to explain

We **return `None` and set `last_error`** instead of letting exceptions escape. Reason: the user interface
only needs "did it work, and if not, what do I tell the farmer?" This keeps `app.py` simple.

## Show it live

1. Dashboard → choose Kano → **Get assessment** (works).
2. Type `9.61, 6.55` under "Other" (coordinates, no search needed).
3. Type `J0s!!` (rejected by regex before any request).
4. Turn off Wi-Fi and press the button (friendly "couldn't reach the weather service" message).
5. In a terminal: `python -m unittest tests.test_weather_client -v`

## Questions you may be asked

1. **What is `timeout` for?** So a slow or dead server cannot freeze the app.
2. **What does `raise_for_status()` do?** Raises an exception for HTTP error codes (4xx, 5xx) so our `except` handles them.
3. **Why catch `RequestException` and `ValueError` separately?** The first covers network and HTTP problems; the second covers a reply that is not valid JSON.
4. **Why filter by `country_code == "NG"`?** The geocoder searches the whole world; many names exist in several countries.
5. **Why return `None` instead of raising?** The UI shows `last_error` to the user and carries on.
6. **Is an API key needed for Open-Meteo?** No, it is free for non-commercial use.
7. **How do the tests work without internet?** `unittest.mock.patch` replaces `requests.get` with a fake that returns what we choose or raises a chosen error.
8. **What is soil moisture 0 to 1 cm?** Modelled water content of the top centimetre of soil, in cubic metres of water per cubic metre of soil.
9. **Why timezone Africa/Lagos?** So each forecast day starts at midnight Nigerian time.
10. **How would you retry a failed request?** Wrap the call in a loop of 2 or 3 attempts and wait a second between them (see task 1).

## Make it yours (do at least two, commit them with your name)

1. **Retry once on timeout** in `search_location` and `get_weather`. Add a test using `side_effect=[Timeout(), good_response]`.
2. **Add `daily` data**: also request `temperature_2m_max`, `temperature_2m_min` and `precipitation_sum` under `daily`, and write a test that the key is in the result.
3. **Accept a country argument in the UI**: let `search_location` take `country_code` from the app (a dropdown for Ghana or Niger) and test with a mock.

## 60-second script

"I built the WeatherClient. It first checks the place name with a regular expression so we do not send bad
requests. Then it asks Open-Meteo for the location, picks the Nigerian match, and downloads a 7-day hourly
forecast: temperature, rain, humidity and soil moisture. Every failure (no internet, timeout, server error,
unknown town or empty forecast) is caught and turned into a plain message in `last_error`, so the app
never crashes. I tested all of those cases without internet using mocks."
