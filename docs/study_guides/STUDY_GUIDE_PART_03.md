# Part 3: Weather Alerts and Season Calendar

**Name:** ____________________

**Your job in one sentence:** you warn farmers about weather that could damage the crop, and you create the
season calendar (planting → weeding → harvest) with reminders.

## Your files

| File | What it is |
|---|---|
| `modules/weather_alerts.py` | `WeatherAlerts` class |
| `modules/planting_calendar.py` | `PlantingCalendar` class and `CROP_ACTIVITIES` |
| `tests/test_alerts_and_calendar.py` | 9 tests |

## Where you fit

The Dashboard and Weather page call `WeatherAlerts().generate_alerts(weather)`. Saved plans and reminders call
`PlantingCalendar().generate_schedule(...)` and `.reminders(...)`.

## Brief concepts you demonstrate

- **Date/time handling:** `datetime`, `date`, `timedelta`, `strptime`.
- **OOP:** two small classes with one job each.
- **Exception handling:** bad dates and bad plans are skipped, not crashed on.

## Code walkthrough: `weather_alerts.py`

**Constants:** `HEAVY_RAIN_MM = 30`, `HEAT_DAY_C = 37`, `HEATWAVE_DAYS = 3`, `DRY_DAY_MM = 1`, `DRY_SPELL_DAYS = 5`.

**`_daily(weather)`**: reads the hourly lists and builds `{date: {"max": hottest hour, "rain": total}}`. Missing (`None`) values are skipped.

**`_longest_run(flags)`** (static method): given a list like `[False, True, True, False, True, True, True]` it returns
`(length, start_index)` of the longest run of `True`: here `(3, 4)`. It walks the list, adds 1 to `length` for each
`True`, resets to 0 for each `False`, and remembers the best run. This one small function powers both the heatwave
and dry-spell checks.

**`generate_alerts(weather)`**
1. No data → "Weather forecast data is incomplete."
2. **Heavy rain:** any day with 30 mm or more → "HEAVY RAINFALL WARNING" with the date.
3. **Heatwave:** make a list of hot days (daily maximum 37 °C or more). A run of 3+ → "HEATWAVE WARNING"; some hot days but no run → "HIGH TEMPERATURE ADVISORY".
4. **Dry spell:** list of dry days (under 1 mm). A run of 5+ → "DRY SPELL WARNING"; otherwise if the week's total rain is under 2 mm → "LOW RAINFALL ADVISORY".
5. If nothing was added → "No major weather alerts".

The words **WARNING** and **ADVISORY** matter: `app.py` colours alerts red or amber by looking for them.

## Code walkthrough: `planting_calendar.py`

- `CROP_ACTIVITIES`: for each crop, the weeding activities and how many days after planting they happen.
- `generate_schedule(crop, planting_date)`: if the date is text, `datetime.strptime(text, "%Y-%m-%d").date()` converts it
  (this raises `ValueError` for bad text). It starts the list with "Planting", adds each weeding at
  `planting_date + timedelta(days=n)`, and ends with "Estimated harvesting" at `planting_date + timedelta(days=crop.growth_duration)`.
  Example: maize planted 1 Jan 2026 → weeding 22 Jan and 12 Feb, harvest 11 Apr.
- `reminders(plans, within_days=7, overdue_days=3)`: for every saved plan it gets the crop, builds the schedule inside
  `try/except (KeyError, ValueError)` (so a damaged plan is skipped), computes `days_left = (item_date - today).days`,
  and keeps activities from 3 days ago up to 7 days ahead. `sorted(..., key=lambda entry: entry["date"])` puts the soonest first.

## Show it live

1. Dashboard: open the alerts expander and read each alert.
2. My Farms → Saved plans: the reminders list at the top, then a plan's season calendar chart.
3. Terminal: `python -m unittest tests.test_alerts_and_calendar -v`
4. Show the constants at the top of `weather_alerts.py` and explain that changing `HEAT_DAY_C` changes the app.

## Questions you may be asked

1. **Why 30 mm, 37 °C and 5 days?** Planning estimates we chose; they are named constants so they can be adjusted for a region.
2. **What does `_longest_run` return for `[1, 0, 0]`?** `(1, 0)`: a run of length 1 starting at index 0.
3. **What is the difference between `datetime` and `date`?** `datetime` has date and time; `date` is the day only. We only need days.
4. **What does `timedelta` do?** Represents a length of time so we can add days to a date.
5. **What does `"%Y-%m-%d"` mean?** Year-month-day format, for example 2026-12-31.
6. **Why `try/except` inside `reminders`?** One bad plan must not break the whole list.
7. **Why a static method?** `_longest_run` does not need `self`; it only works on its input.
8. **Why separate WARNING and ADVISORY?** WARNING means act now; ADVISORY means keep watching.
9. **Are the weeding days accurate for every farm?** No: they are initial planning estimates.
10. **Why do reminders include overdue activities?** A farmer who missed weeding by 2 days still needs to see it.

## Make it yours

1. **Add a cool-night advisory**: if any day's minimum temperature is below 15 °C, add "COOL NIGHT ADVISORY". Add a helper data case in `tests/helpers.py` and a test.
2. **Add a fertiliser step** to `CROP_ACTIVITIES` for maize at day 28 and check the calendar chart and tests update.
3. **Make reminders adjustable**: add a `within_days` slider in the app (coordinate with Part 7) and test with a plan dated exactly 8 days ahead.

## 60-second script

"I built the alerts and the season calendar. The alerts module groups the 7-day forecast into days and checks
three dangers: a day with 30 mm or more of rain, three or more days in a row at 37 °C or above, and five or more
nearly dry days in a row. A small function finds the longest run in a list, and I reuse it for both heatwaves and
dry spells. The calendar adds planting, two weeding dates and the harvest date using `timedelta`, and the reminders
function lists what is due in the next 7 days across all saved plans, skipping any damaged plan."
