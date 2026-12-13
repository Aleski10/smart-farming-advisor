# Part 2: Crop Model and Planting Advice

**Name:** ____________________

**Your job in one sentence:** you turn raw forecast numbers into farming advice: how suitable is each day,
when is the best planting window, how much irrigation is needed, and what pests or diseases to watch for.

## Your files

| File | What it is |
|---|---|
| `modules/crop.py` | `Crop` class, `CROP_DATABASE`, `get_crop()` |
| `modules/planting_advisor.py` | `PlantingAdvisor` class (the biggest module) |
| `tests/test_crop_and_advisor.py` | 11 tests |

## Where you fit

`run_assessment()` in `app.py` does `PlantingAdvisor(crop, weather)` then calls `generate_advice()` (text) and
`details()` (data for the cards). The Dashboard and Crop Advisor pages and the Gemini prompt all use your output.

## Brief concepts you demonstrate

- **OOP:** a class with data (`crop`, `weather`) and methods; `Crop` objects stored in a dictionary.
- **Exception safety:** missing or `None` forecast values never crash it; unsupported crop returns `None`.
- **Date/time grouping:** hourly values grouped into days.

## Code walkthrough: `crop.py`

- `Crop.__init__` stores `name`, `min_temperature`, `max_temperature`, `growth_duration` (days), `water_requirement` ("Low", "Moderate" or "High").
- `check_temperature(t)` returns "too low", "too high" or "suitable".
- `CROP_DATABASE` is a dictionary: key is the lower-case name, value is a `Crop` object. Adding a crop means adding one line.
- `get_crop(name)` uses `.get(name.lower())`, so `"MAIZE"` works and an unknown crop returns `None` (**unsupported crop** handling).

## Code walkthrough: `planting_advisor.py`

**Constants at the top**: `CROP_RISKS` (pests and diseases per crop for wet, dry and normal conditions),
`WEEKLY_RAIN_NEED` (15, 25, 40 mm) and `DAILY_RAIN_NEED` (1, 2, 5 mm). These are our planning estimates.

**`daily_summary()`** (the key method)
1. Reads the hourly lists safely with `or []` and checks the index exists, because values can be missing.
2. Uses `grouped.setdefault(date_text, {...})` to make one record per date. `str(stamp)[:10]` cuts "2026-12-10T05:00" down to "2026-12-10".
3. Adds each hour's temperature, humidity and soil moisture to lists and **adds up** the rain.
4. Builds one dictionary per day with `avg_temp`, `max_temp`, `rain`, `humidity`, `soil`, then calls `_rate_day`.
5. Saves the result in `self._days` so the work is done once (caching).

**`_rate_day(day)`**: rules checked **in order**, first match wins:
1. average temperature below the crop minimum → Poor, "Too cool"
2. above the crop maximum → Poor, "Too hot"
3. rain 30 mm or more → Poor (washes seed away, waterlogging)
4. rain 20 to 30 mm → Fair, "Very wet"
5. rain below the crop's daily need → Fair, "Dry; plant only if you can irrigate"
6. otherwise → Good

**`best_planting_window()`**: looks for the longest run of consecutive **Good** days. If there is none, it
tries the longest run of **Good or Fair** days. It remembers `best_length` and `best_start` while looping:
if the current run is longer than the best so far, it replaces it. The result includes `irrigation_only`:
true when every day in the window is only "Fair" because it is dry. The app then says "no rain-fed window this week".

**`irrigation_advice()`**: weekly rain is scaled as `sum(rain) * 7 / number_of_days`. `shortfall = need - weekly_rain`.
More than half the need missing → "High"; some missing → "Moderate"; none missing → "Low". Soil moisture of the first
3 days adds a note: below 0.15 "dry", above 0.35 "wet".

**`pest_disease_risks()`**: humid (average 75% or more, or rain on 4+ days) → disease list for wet weather;
hot and dry (average 31 °C or more and under 10 mm a week) → pest list for dry weather; otherwise the normal list.
These are **general risks, not outbreak reports**.

**`details()`** bundles days, window, irrigation and pests for the cards. **`generate_advice()`** makes the list of
sentences shown under "What to do" and sent to Gemini.

## Show it live

1. Dashboard → Kano/Maize → open "Day-by-day planting ratings" and read two rows aloud with their reasons.
2. Change the crop to Rice and show that the ratings change (different temperature range and water need).
3. Terminal: `python -m unittest tests.test_crop_and_advisor -v`
4. Python shell: `from modules.crop import get_crop; get_crop("banana")` → `None`.

## Questions you may be asked

1. **Why a dictionary of `Crop` objects?** Fast lookup by name and easy to add crops.
2. **What is the difference between a class and an object?** `Crop` is the blueprint; `Crop("Maize", 18, 32, 100, "Moderate")` is one object.
3. **Why do the rating rules run in order?** The first matching rule wins, so serious problems (temperature, heavy rain) are checked first.
4. **Where do the thresholds come from?** Team planning estimates, kept as named constants so they can be changed. They are not agronomic standards.
5. **What does `setdefault` do?** Returns the existing value for a key, or creates it if missing.
6. **Why cache `_days`?** `daily_summary` is called by several methods; we only compute it once.
7. **What happens if the forecast has missing values?** They are skipped; if no temperatures exist, `generate_advice` returns "Forecast data is incomplete".
8. **Why is "Fair" because of dryness treated specially?** A week with no rain is not a real planting window for rain-fed farming; `irrigation_only` tells the app to say so.
9. **Is the pest list real?** The pests and diseases are well-known risks for each crop; the *risk level* is only a weather-based estimate.
10. **How would you add a crop?** One line in `CROP_DATABASE`, activities in `planting_calendar.py`, pests in `CROP_RISKS` (see task 1).

## Make it yours

1. **Add a new crop** (for example sorghum or yam): the database line, its weeding days (Part 3 file) and its risks. Run the app and show it in the dropdown. Add a test.
2. **Add a rule**: rate a day "Poor" if the *night* minimum temperature is below the crop minimum minus 3 °C. Update the reason text and test it with the `hot`/`normal` helper data.
3. **Make the thresholds configurable**: move the 30 mm and 20 mm numbers into constants at the top of the file and use them in `_rate_day`.

## 60-second script

"I built the crop model and the planting advisor. A `Crop` object holds a crop's temperature range, growth
period and water need. The `PlantingAdvisor` groups the hourly forecast into days, rates each day Good, Fair or Poor
with a reason, then finds the longest run of good days as the best planting window. It also estimates irrigation
need by comparing forecast rain with what the crop needs, and gives a pest and disease watch list based on
humidity, rain and heat. If a week is completely dry it says plainly that planting needs irrigation."
