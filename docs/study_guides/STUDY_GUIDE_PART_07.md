# Part 7: Interface B: Farms, Activity Log, Reminders and AI Page

**Name:** ____________________

**Your job in one sentence:** you built everything the user does with their own farms: save plans, see season
calendars and reminders, log activities per plot, download CSV files, and open the AI explanation page.

## Your files

| File | What it holds |
|---|---|
| `ui/farms.py` | `days_until`, `timing_chip`, `plot_label`, `schedule_chart`, `show_saved_plans`, `show_reminders`, `show_activity_log` |
| `ui/sidebar.py` | `PAGES` list and `render_sidebar()` (menu, active-assessment box, Clear button) |
| `ui/page_farms.py` | My Farms page with three tabs |
| `ui/page_ai.py` | AI Assistant page |

Part 6 owns `ui/theme.py`, `ui/components.py`, `ui/analysis.py`, `ui/charts.py` and the Dashboard, Weather and Crop Advisor pages.
`app.py` is shared: agree with Part 6 before editing it.

## Where you fit

You are the main user of Part 4's storage classes (`FarmStorage`, `FarmLogStore`) and Part 3's `PlantingCalendar`.
The AI page calls Part 5's `AIAdvisor`.

## Brief concepts you demonstrate

- **File handling in use:** saving plans, logging activities, CSV downloads (`st.download_button`).
- **Season calendar and reminders** (planting → weeding → harvest).
- **Exception handling in the UI:** `try/except` around saves and AI calls, with `st.error`.
- **Per-plot activity log** (a brief requirement).

## Code walkthrough

**My Farms → New plan tab** (`ui/page_farms.py`): a `st.form` with `clear_on_submit=True` (fields reset after saving).
On submit it validates the location with `validate_location_name`, checks the farmer's name, builds the season calendar with
`PlantingCalendar().generate_schedule(...)`, and calls `FarmStorage().save_plan({...})` including a `season_calendar` list
(activity + ISO date). The `try/except` shows `st.error` if the storage layer raises `ValueError`.

**`show_saved_plans()`**: loads plans; shows three KPI tiles (number of plans, total hectares, upcoming plantings); search box and crop filter;
then one bordered card per plan with a timing chip (`timing_chip(days_until(date))` → "In 12 days"). Inside each card, an expander shows
`schedule_chart` (a plotly timeline), a table, a **CSV download**, and a **delete** button.
Delete uses a **two-step confirmation** stored in `st.session_state.confirm_delete` so a plan is never removed by one accidental click.
Chart and button `key=` values include the plan's index so Streamlit never sees two widgets with the same key.

**`show_reminders(within_days)`**: calls `PlantingCalendar().reminders(plans)` and draws a card per task with a chip: red "ago" for overdue,
green "today", amber "in n days".

**`show_activity_log()`**: a form with plot (from `plot_label(plan)`), activity (from `ACTIVITY_TYPES`), date, and notes.
On submit it calls `FarmLogStore().add_entry(...)`; `ValueError` (bad input) and `OSError` (disk problem) are caught separately.
Below, the history table (sortable, filter by plot) shows date, plot, activity, notes and the numbers extracted from the notes
("Rain noted (mm)", "Temp noted (°C)"); there is a CSV download and a "Remove an entry" expander.

**Sidebar** (`ui/sidebar.py`): `st.radio` for the pages, a status box showing the active assessment, and a **Clear assessment** button.

**AI page** (`ui/page_ai.py`): if no assessment exists, `empty_state`. Otherwise a button calls `AIAdvisor().generate_explanation(...)` inside
`try/except Exception`; the result is saved in `st.session_state.ai_explanation` and shown with a download button.

## Show it live

1. My Farms → New plan: enter "Amina", "Back field", "Kano", Maize, 2 ha, a date → Save.
2. Saved plans: reminders at the top, the plan's calendar chart, download CSV, try delete (two-step).
3. Activity log: log "Weeding", note "Weeded all plot, 12 mm rain, 34 °C" → see the extracted numbers in the table. Download the CSV.
4. Show `data/farm_plans.json` and `data/farm_logs.json` updated (explain with Part 4).
5. AI Assistant page: explain the assessment.

## Questions you may be asked

1. **What does `clear_on_submit=True` do?** Empties the form fields after a successful submit.
2. **Why a confirmation step before delete?** Deleting data cannot be undone, so we ask twice.
3. **What is `session_state` used for in your part?** Remembering which plan is awaiting delete confirmation, and the last AI explanation.
4. **Why are widget `key`s needed in loops?** Streamlit needs a unique identity for each widget; we use the plan's index.
5. **Where does the data go when the user presses Save?** `FarmStorage.save_plan` validates it and writes `data/farm_plans.json`.
6. **How are reminders computed?** `PlantingCalendar.reminders` builds each plan's schedule and keeps activities from 3 days ago to 7 days ahead.
7. **What is the CSV download?** `st.download_button` with `table.to_csv(index=False)`: it hands the user a file; it does not write on the server.
8. **What errors can saving produce?** `ValueError` for invalid input and `OSError` for disk problems; both show a message.
9. **How does the log connect to a plot?** Each log entry stores the `plot_label` text of the plan.
10. **What if there are no plans yet?** Each section shows a friendly "create a plan first" message.

## Make it yours

1. **Edit a plan**: add an "Edit" option in `show_saved_plans` (ask Part 4 for `FarmStorage.edit_plan`, or write it together) and test by hand.
2. **Activity filter**: add a multiselect to the log history to filter by activity type.
3. **Monthly chart**: a bar chart on the log tab showing how many activities were logged per month (`pd.to_datetime` and `groupby`).

## 60-second script

"I built the farm management side. A farmer saves a plan with a plot name, crop, size and planting date; the plan is validated and saved to JSON with its
season calendar. Saved plans show a countdown, a timeline chart, a CSV download and a safe two-step delete. Reminders list what is due in the next
7 days across all plots. The activity log records what was done on each plot and automatically extracts rainfall and temperature numbers from the notes.
All saves are wrapped in exception handling so the user sees a clear message instead of a crash."
