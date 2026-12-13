# Part 4: File Handling and Regex Validation

**Name:** ____________________

**Your job in one sentence:** you make sure the app's data is saved safely to files and that bad input
(names, coordinates, dates) is stopped before it gets in.

## Your files

| File | What it is |
|---|---|
| `modules/farm_storage.py` | `FarmStorage`: saves farm plans to `data/farm_plans.json` |
| `modules/farm_log_store.py` | `FarmLogStore`: saves the activity log to `data/farm_logs.json` |
| `utils/validators.py` | All regular expressions |
| `tests/test_storage.py`, `tests/test_validators.py` | 19 tests |
| `data/farm_plans.json`, `data/farm_logs.json` | The saved data |

## Where you fit

Part 7's pages call your classes to save and load. Part 1 calls `validate_location_name`. The Dashboard calls
`parse_coordinates`. `FarmLogStore` calls the extraction functions to read numbers out of notes.

## Brief concepts you demonstrate

- **File handling:** open, read, write JSON; create folders; safe writing; CSV export in the UI.
- **Regular expressions:** validate coordinates and location names, validate dates, extract rainfall (mm) and temperature (°C).
- **Exception handling:** missing file, corrupted file, invalid input.
- **OOP:** `FarmLogStore` is one of the classes named in the brief.

## Code walkthrough: `farm_storage.py`

- `__init__(file_path=None)`: by default the file is `data/farm_plans.json` in the project folder:
  `Path(__file__).resolve().parent.parent / "data"` means "this file's folder, then one level up". It creates the
  folder if needed (`mkdir(parents=True, exist_ok=True)`). Passing your own `file_path` lets the tests use a temporary file.
- `load_plans()`: `open(..., encoding="utf-8")` and `json.load`. `except FileNotFoundError` (first run) and
  `except json.JSONDecodeError` (damaged file) both return an empty list, so the app still opens. `isinstance(data, list)` guards against a file that holds something else.
- `_write(plans)`: **safe saving**. It writes to `plans.tmp` first, then `replace()` swaps it in. If the computer
  crashes halfway, the old file is still intact instead of half-written.
- `save_plan(plan)`: checks the required fields exist, the crop is supported (`get_crop`), and the date is valid
  (`validate_date_text`), raising `ValueError` with a clear message. Then it loads, appends, and writes.
- `delete_plan(index)`: removes one plan by position and returns `True` or `False`.

## Code walkthrough: `farm_log_store.py`

- `ACTIVITY_TYPES`: the allowed activity names (Planting, Weeding, Irrigation, ...).
- `add_entry(plot, activity, date_text, notes)`: validates plot, activity and date; then builds a dictionary with a short
  unique `id` (`uuid.uuid4().hex[:8]`), the notes, and two lists extracted from the notes: `rain_mm_noted` and `temp_c_noted`.
  Example: notes "12 mm rain, 34 °C" → `[12.0]` and `[34.0]`.
- `delete_entry(entry_id)`: keeps every entry except the one with that id; returns whether something was removed.

## Code walkthrough: `validators.py` (the regular expressions)

| Pattern | Meaning | Matches | Rejects |
|---|---|---|---|
| `^[A-Za-z][A-Za-z .,'\-]{1,59}$` | starts with a letter, then 1 to 59 letters, spaces, commas, dots, apostrophes or hyphens | `Kano`, `Port Harcourt`, `Jos, Plateau State` | `J0s`, `<script>`, `12345` |
| `^\s*(-?\d{1,3}(?:\.\d+)?)\s*[,;\s]\s*(-?\d{1,3}(?:\.\d+)?)\s*$` | two numbers (optional minus, 1 to 3 digits, optional decimals) separated by comma, semicolon or space | `9.61, 6.55` | `Kano` |
| `^\d{4}-\d{2}-\d{2}$` | four digits, dash, two digits, dash, two digits | `2026-12-31` | `31/12/2026` |
| `(\d+(?:\.\d+)?)\s*mm\b` | a number followed by "mm" | `12 mm`, `3.5mm` | `12 meters` |
| `(-?\d+(?:\.\d+)?)\s*°?\s*C\b` | a number followed by °C or C | `34 °C`, `36.5C` | `5 Cows` |

Reading the symbols: `^` start, `$` end, `\d` a digit, `{4}` exactly four, `+` one or more, `?` optional,
`(...)` a **group** we can pull out, `(?:...)` a group we do not capture, `\s` whitespace, `\b` a word boundary.

- `validate_location_name(text)` returns `None` when fine, or a message.
- `parse_coordinates(text)` returns `(lat, lon)` if the text is a pair, `None` if it is not, and raises `ValueError` if it is outside Nigeria's bounding box (lat 4.2 to 13.9, lon 2.6 to 14.7).
- `validate_date_text(text)`: the regex checks the **shape**, then `strptime` checks the **calendar** (so `2026-02-30` fails). We need both.
- `extract_rainfall_mm` and `extract_temperatures_c` use `re.findall` and convert to floats.

## Show it live

1. Open `data/farm_plans.json` in a text editor, save a plan in the app, and show the new entry appear.
2. Type `J0s!!` as a location → rejected. Type `51.5, -0.1` → "outside Nigeria". Type `9.61, 6.55` → accepted.
3. My Farms → Activity log: add a note "12 mm rain, 34 °C"; show the "Rain noted" and "Temp noted" columns.
4. Edit the JSON file to be broken (remove a bracket), restart: the app still opens (corrupt file handled). Restore it afterwards.
5. `python -m unittest tests.test_storage tests.test_validators -v`

## Questions you may be asked

1. **Why JSON and not CSV?** JSON keeps nested data (a plan holds a calendar list). We offer CSV downloads for people who want a spreadsheet.
2. **What is the temp file for?** To avoid corrupting the real file if saving is interrupted.
3. **Why both a regex and `strptime` for dates?** Regex checks the format; `strptime` knows real calendars (30 February).
4. **What does `r"..."` mean?** A raw string: backslashes are kept as they are, which regex needs.
5. **What is a capture group?** Brackets that mark the part of the match you want to extract.
6. **What is the difference between `match` and `findall`?** `match` tests from the start of the text; `findall` returns every matching piece anywhere.
7. **Why `encoding="utf-8"`?** So symbols like `°` and names with accents save and load correctly.
8. **What happens if `farm_plans.json` does not exist?** `FileNotFoundError` is caught and the list starts empty; the file is created on first save.
9. **How do the tests avoid touching real data?** They pass a temporary file path into the store.
10. **Why a bounding box for coordinates?** To catch typing mistakes such as swapped or foreign coordinates; it is a rough rectangle around Nigeria.

## Make it yours

1. **Validate the farmer's name** with a regex (letters, spaces, hyphen, apostrophe only) and use it in the New plan form; add tests.
2. **Add `edit_plan(index, new_plan)`** to `FarmStorage` with the same validation, and a test.
3. **Export the whole log to CSV from the class**: a method `export_csv(path)` using Python's `csv` module, plus a test that reads it back.

## 60-second script

"I built the storage layer and the validation. Plans and the activity log are saved as JSON in the data folder.
Saving is done safely: we write a temporary file and then replace the real one, and loading handles a missing or
damaged file by starting empty. Inputs are validated with regular expressions: place names, coordinate pairs
inside Nigeria, and dates in year-month-day format, checked again with `strptime` for real calendar dates. The
log also uses regex to pull rainfall in millimetres and temperature in degrees Celsius out of a farmer's notes.
I wrote tests for all of this using temporary files."
