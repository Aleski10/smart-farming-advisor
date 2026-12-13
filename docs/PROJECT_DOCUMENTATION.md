# Smart Farming & Crop Planting Advisor: Project Documentation

## 1. What the project does

Farmers (or extension officers) enter a **location** and a **crop**. The app:

1. Finds the location (Open-Meteo geocoding) or accepts coordinates such as `9.61, 6.55`.
2. Downloads a 7-day hourly forecast: temperature, rainfall, rain probability, humidity, soil moisture.
3. Rates each of the 7 days for planting (Good / Fair / Poor) and picks the **best planting window**.
4. Estimates **irrigation need** and a weather-based **pest and disease watch list**.
5. Raises **warnings** for heavy rain, heatwaves and dry spells.
6. Lets the user save **farm plots and plans**, generates a **season calendar**
   (planting → weeding → harvest), shows **reminders**, and keeps an **activity log** per plot.
7. Optionally asks **Gemini AI** to explain the assessment in simple language.

## 2. Architecture

```
                    +----------------------------+
                    |  app.py  +  ui/  (Streamlit)|
                    +-------------+--------------+
                                  |
    +-------------+---------------+----------------+----------------+
    |             |               |                |                |
WeatherClient  PlantingAdvisor  WeatherAlerts  PlantingCalendar   AIAdvisor
(Open-Meteo)   (uses Crop)      (7-day alerts) (schedule,         (Gemini)
                                               reminders)
    |                                               |
    |                                  FarmStorage / FarmLogStore
    |                                     (JSON files in data/)
    +---------------- utils/validators.py (regex) used by all ------+
```

### Data flow for one assessment

1. User picks a location and crop on the Dashboard and presses **Get assessment**.
2. `run_assessment()` (`ui/analysis.py`) validates the input with `validators`.
3. `WeatherClient.search_location()` → latitude/longitude, then `get_weather()` → forecast JSON.
4. `PlantingAdvisor(crop, weather)` produces advice text and a `details` dictionary
   (day ratings, window, irrigation, pests).
5. Everything is stored in `st.session_state.farm_analysis`, so every page can use it.
6. Pages read that state and draw KPIs, charts and cards. `WeatherAlerts` is called when alerts are shown.
7. On the AI page, `AIAdvisor.generate_explanation()` sends the numbers and advice to Gemini.

### The `ui/` folder

| File | Purpose | Part |
|---|---|---|
| `ui/theme.py` | Colours, CSS, session state | 6 |
| `ui/components.py` | KPI tiles, hero banner, alerts, season cards | 6 |
| `ui/analysis.py` | `run_assessment` and forecast data helpers | 6 |
| `ui/charts.py` | Plotly charts | 6 |
| `ui/page_dashboard.py`, `page_weather.py`, `page_crops.py` | Dashboard, Weather, Crop Advisor pages | 6 |
| `ui/farms.py` | Saved plans, reminders, activity log | 7 |
| `ui/sidebar.py` | Menu and active-assessment box | 7 |
| `ui/page_farms.py`, `page_ai.py` | My Farms and AI Assistant pages | 7 |

## 3. The four required Python concepts

| Concept | Where it is applied |
|---|---|
| **OOP** | `Crop`, `WeatherClient`, `PlantingAdvisor`, `WeatherAlerts`, `PlantingCalendar`, `FarmStorage`, `FarmLogStore`, `AIAdvisor`: each class has one job, state in `__init__`, behaviour in methods |
| **File handling** | JSON read/write in `FarmStorage` and `FarmLogStore` (`data/farm_plans.json`, `data/farm_logs.json`); atomic write (temp file then replace); CSV export of calendars and logs; `.env` for the API key |
| **Exception handling** | Network errors, timeouts, bad HTTP status, invalid JSON, unknown location, empty forecast (`WeatherClient`); missing/corrupt files (`FarmStorage`); invalid input (`ValueError` from validators and stores); Gemini failures (`AIAdvisor`); unsupported crops (`get_crop` returns `None`) |
| **Regular expressions** | `utils/validators.py`: location names, coordinate pairs, `YYYY-MM-DD` dates, extracting rainfall in mm and temperatures in °C from log notes |

## 4. Checklist against the project brief

| Brief requirement | Status | Where |
|---|---|---|
| User enters location and crop | Done | Dashboard form |
| Fetch weather, rainfall, soil moisture, temperature | Done | `WeatherClient.get_weather` |
| Is it a good time to plant | Done | `PlantingAdvisor._rate_day` |
| Best planting window | Done | `PlantingAdvisor.best_planting_window` |
| Irrigation needs | Done | `PlantingAdvisor.irrigation_advice` |
| Likely pest or disease risks | Done | `PlantingAdvisor.pest_disease_risks`, Gemini prompt |
| AI advice (Gemini) | Done | `AIAdvisor` |
| Log planting dates and activities per farm plot | Done | Activity log tab, `FarmLogStore` |
| Season calendar (planting → weeding → harvest) with reminders | Done | `PlantingCalendar`, reminders list |
| Warn on heavy rain, heatwave, dry spell | Done | `WeatherAlerts` |
| Save plots and season plans to a local file | Done | `FarmStorage` (JSON), CSV downloads |
| File handling | Done | see section 3 |
| Exception handling (invalid locations, missing forecast, unsupported crops, network errors, failed API requests) | Done | see section 3 |
| Regex (coordinates, location names, extract mm/°C, validate dates) | Done | `utils/validators.py` |
| OOP classes (Crop, WeatherClient, PlantingAdvisor, FarmLogStore) | Done | `modules/` |

## 5. Rules and thresholds used

These are **planning estimates chosen by the team**, not agronomic standards. They are named constants
and can be changed.

| Rule | Value | File |
|---|---|---|
| Heavy rain day | 30 mm or more in one day | `weather_alerts.py` |
| Hot day / heatwave | daily maximum 37 °C or more / 3 hot days in a row | `weather_alerts.py` |
| Dry day / dry spell | under 1 mm / 5 dry days in a row | `weather_alerts.py` |
| Poor planting day | average temperature outside the crop range, or 30 mm+ rain | `planting_advisor.py` |
| Fair planting day | 20 to 30 mm rain, or too dry (below 1, 2 or 5 mm for low, moderate, high water crops) | `planting_advisor.py` |
| Weekly rain needed | 15, 25, 40 mm for low, moderate, high water crops | `planting_advisor.py` |
| Dry / wet topsoil | below 0.15 / above 0.35 | `planting_advisor.py` |
| Disease risk | humidity 75% or more, or rain on 4+ days | `planting_advisor.py` |
| Pest risk | average 31 °C or more and under 10 mm rain a week | `planting_advisor.py` |
| Weeding / harvest days | per crop, days after planting | `planting_calendar.py` |

## 6. Data files

`data/farm_plans.json` (list of plans):

```json
{"farmer_name": "Amina", "plot_name": "Back field", "location": "Kano", "crop": "maize",
 "farm_size": 2.0, "planting_date": "2026-12-20",
 "season_calendar": [{"activity": "Planting", "date": "2026-12-20"}, "..."]}
```

`data/farm_logs.json` (list of entries):

```json
{"id": "a1b2c3d4", "plot": "Amina · Back field · Maize", "activity": "Weeding",
 "date": "2026-12-15", "notes": "12 mm rain, 34 °C", "rain_mm_noted": [12.0], "temp_c_noted": [34.0]}
```

## 7. Testing

51 automated tests in `tests/` run without internet or an API key (a fake forecast and mocks are used).

| Test file | Covers |
|---|---|
| `test_validators.py` | location, coordinate, date validation; mm and °C extraction |
| `test_crop_and_advisor.py` | crop lookup, day ratings, planting window, irrigation, pest risk |
| `test_alerts_and_calendar.py` | alerts, schedule dates, reminders |
| `test_storage.py` | JSON round trip, corrupted files, validation, delete, log entries |
| `test_weather_client.py` | network errors, timeouts, not found, empty forecast (mocked) |
| `test_ai_advisor.py` | missing key, prompt content, API failure (mocked) |

Run: `python -m unittest discover -s tests -t . -v`

Manual checks: run the app with a dry city (Kano), a wet city (Port Harcourt), coordinates (`9.61, 6.55`),
a bad name (`J0s!!`), and with the internet switched off.

## 8. Limitations (be honest about these in the presentation)

- Forecast covers 7 days only. Planting season, soil type and crop variety are **not** considered.
- Thresholds and pest lists are general estimates, not local agronomic advice or outbreak reports.
- The crop database has four crops. Weeding and harvest days are approximate.
- Data is stored in local JSON files: one machine, no user accounts.
- AI text can be wrong. It is given the system's numbers and told not to invent data, but it must be checked.

## 9. Future work

Hausa/Yoruba/Igbo language option; more crops and states; soil-type input; SMS or WhatsApp reminders;
a database instead of JSON; a chat box on the AI page.
