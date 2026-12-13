# Presentation Plan (about 20 minutes for 7 members)

Everyone speaks. Each person presents their own part (about 2 to 3 minutes) and answers questions on it.

## Order and live demo script

| Order | Who | Time | What to say and show |
|---|---|---|---|
| 1 | Part 6 | 3 min | Problem and users. Open the Dashboard. Choose Kano and Maize, press **Get assessment**. Explain the KPI tiles, chart and temperature-fit gauge. |
| 2 | Part 1 | 2 min | Where the data comes from: Open-Meteo. Show a coordinates search (`9.61, 6.55`). Switch off Wi-Fi, run again, show the friendly error message. |
| 3 | Part 2 | 3 min | Crop class and PlantingAdvisor. Show the day-by-day ratings and why each day got its rating. Show irrigation and pest cards. |
| 4 | Part 3 | 2 min | Open the alerts expander. Explain the three alert types. Show the season calendar and reminders. |
| 5 | Part 7 | 3 min | My Farms: save a plan, show the schedule chart, log an activity with the note "12 mm rain, 34 °C". Download the CSV. |
| 6 | Part 4 | 3 min | Open `data/farm_plans.json` and `farm_logs.json`. Show the regex in `validators.py`. Type `J0s!!` as a location and show the rejection. Show that mm and °C were extracted from the note. |
| 7 | Part 5 | 3 min | AI Assistant page: generate an explanation. Explain the prompt, why the AI is given the system's numbers, and what happens without a key. |
| 8 | All | 2 min | Run `python -m unittest discover -s tests -t . -v` on screen. Limitations and future work. Questions. |

## Before the day

- Run the full demo twice on the laptop you will present with, on the real internet connection.
- Have `.env` ready. Have a backup: screenshots of each page in case the internet or API fails.
- Reset test data if you want a clean demo (keep a copy of `data/`).

## Answering questions

- If you do not know, say what the code does and what you would check, then show the file. Do not guess.
- If a thresholds question comes up (why 30 mm?), say they are planning estimates chosen by the team
  and kept as named constants so they can be changed.
- Be clear what is general reference data and what comes from the live forecast.
