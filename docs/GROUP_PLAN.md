# Group Plan: who owns what

The brief says every member must contribute, present their own part, and answer questions on it.
So the project is split into seven parts. Each part has: code files you own, a study guide, tests, and
three "make it yours" tasks to do yourself.

| # | Part | Main files | Concepts from the brief | Member |
|---|---|---|---|---|
| 1 | Weather data and API handling | `modules/weather_client.py`, `tests/test_weather_client.py` | Requests/JSON, exception handling | ________ |
| 2 | Crop model and planting advice | `modules/crop.py`, `modules/planting_advisor.py`, `tests/test_crop_and_advisor.py` | OOP, date grouping | ________ |
| 3 | Alerts and season calendar | `modules/weather_alerts.py`, `modules/planting_calendar.py`, `tests/test_alerts_and_calendar.py` | Date/time, algorithms | ________ |
| 4 | File handling and regex validation | `modules/farm_storage.py`, `modules/farm_log_store.py`, `utils/validators.py`, `tests/test_storage.py`, `tests/test_validators.py` | File handling, regex, exceptions | ________ |
| 5 | AI integration (Gemini) | `modules/ai_advisor.py`, `tests/test_ai_advisor.py` | API use, exceptions, mocking | ________ |
| 6 | Interface A: look, dashboard, weather, crop pages | `ui/theme.py`, `ui/components.py`, `ui/analysis.py`, `ui/charts.py`, `ui/page_dashboard.py`, `ui/page_weather.py`, `ui/page_crops.py` | Streamlit, pandas, plotly | ________ |
| 7 | Interface B: farms, activity log, AI page | `ui/farms.py`, `ui/sidebar.py`, `ui/page_farms.py`, `ui/page_ai.py` | Streamlit forms, file handling in use | ________ |

## If your group is smaller

| Members | Merge like this |
|---|---|
| 6 | Join part 5 with part 1 |
| 5 | Also join part 3 with part 2 |
| 4 | Also join part 7 with part 6, and part 4 stays alone |

## Rules for the group

1. **Everyone runs the app and the tests on their own laptop** before the presentation.
2. **Everyone can explain their files line by line** and change a number or add a small feature live.
3. **Do your "make it yours" tasks.** They are small changes you write, test and commit yourself.
   They make your contribution real and easy to prove.
4. **Follow `docs/GIT_GUIDE.md`.** Use Git with your own name. Commit your own tasks and tests with clear messages
   (for example "Part 3: add cool-night advisory"). The commit history is the evidence of contribution.
5. Fill in the contribution log below as you go.

## Contribution log (each member fills their own rows)

| Member | Part | Task or change | Files touched | Date | Tested how |
|---|---|---|---|---|---|
| | | | | | |
| | | | | | |
| | | | | | |

## Setup for every member (15 minutes)

```bash
python -m venv venv
venv\Scripts\activate          # Windows   (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
python -m unittest discover -s tests -t . -v      # all tests should say OK
streamlit run app.py
```

Gemini key: create `.env` containing `GEMINI_API_KEY=your_key_here`. Never share it or commit it.
