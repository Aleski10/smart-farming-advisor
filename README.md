# Smart Farming & Crop Planting Advisor

A Streamlit app that helps Nigerian farmers decide **whether it is a good time to plant**.
Enter a location and a crop; the app fetches the 7-day forecast (Open-Meteo), rates each day for
planting, suggests the best planting window, estimates irrigation need and pest/disease risk,
warns about heavy rain, heatwaves and dry spells, keeps a season calendar and an activity log for
each farm plot, and can explain everything in plain language with Gemini AI.

## Run it

```bash
pip install -r requirements.txt
# put your Gemini key in a file named .env (same folder as app.py):
#   GEMINI_API_KEY=your_key_here
streamlit run app.py
```

The app works without a Gemini key; only the AI Assistant page needs it.

## Run the tests (no internet or API key needed)

```bash
python -m unittest discover -s tests -t . -v
```

## Folder map

| Path | What it is |
|---|---|
| `app.py` | Streamlit entry point: sets up the page and picks which page to show |
| `ui/` | The Streamlit pages, charts and components (Parts 6 and 7) |
| `modules/crop.py` | `Crop` class and the crop database |
| `modules/weather_client.py` | `WeatherClient`: Open-Meteo geocoding and forecast |
| `modules/planting_advisor.py` | `PlantingAdvisor`: day ratings, planting window, irrigation, pest risk |
| `modules/weather_alerts.py` | `WeatherAlerts`: heavy rain, heatwave, dry spell |
| `modules/planting_calendar.py` | `PlantingCalendar`: season schedule and reminders |
| `modules/farm_storage.py` | `FarmStorage`: saves farm plans to JSON |
| `modules/farm_log_store.py` | `FarmLogStore`: saves the activity log to JSON |
| `modules/ai_advisor.py` | `AIAdvisor`: Gemini explanation |
| `utils/validators.py` | Regular-expression validation and extraction |
| `tests/` | Automated unit tests |
| `data/` | Saved plans and logs (JSON) |
| `docs/` | Documentation, group plan, Git guide, presentation plan, study guides |
| `scripts/check_setup.py` | Checks your computer is ready (`python scripts/check_setup.py`) |

New to the team? Start with `docs/GIT_GUIDE.md`, then `docs/PROJECT_DOCUMENTATION.md`.
