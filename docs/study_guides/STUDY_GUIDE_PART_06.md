# Part 6: Interface A: Look, Dashboard, Weather and Crop Pages

**Name:** ____________________

**Your job in one sentence:** you built the face of the app: the design, the Dashboard, the Weather page,
the Crop Advisor page and the charts, and you wire the user's input to the backend classes.

## Your files

| File | What it holds |
|---|---|
| `ui/theme.py` | Design tokens (`FOREST`, `LEAF`, `RAIN`, `SUN`), the CSS block (`apply_theme`), session state (`init_session_state`), `QUICK_LOCATIONS` |
| `ui/components.py` | `render_html`, `kpi`, `hero`, `empty_state`, `show_recommendations`, `show_alerts`, `show_season_cards` |
| `ui/analysis.py` | `hourly_frame`, `first_value`, `weather_summary`, `outlook_label`, **`run_assessment`** |
| `ui/charts.py` | `style_figure`, `forecast_chart`, `outlook_gauge`, `daily_summary` |
| `ui/page_dashboard.py`, `ui/page_weather.py`, `ui/page_crops.py` | The three pages |
| `app.py` | Shared entry point (small; agree with Part 7 before editing it) |

Part 7 owns `ui/farms.py`, `ui/sidebar.py`, `ui/page_farms.py` and `ui/page_ai.py`.

## Where you fit

You call everyone else's classes: `WeatherClient` (1), `PlantingAdvisor` (2), `WeatherAlerts` (3), the validators (4).
Your page results are what the audience sees first.

## Brief concepts you demonstrate

- **Streamlit** (the UI technology named in the brief).
- **Exception handling in the UI:** errors are caught in `run_assessment` and shown with `st.error`.
- **Regex in use:** `parse_coordinates` and `validate_location_name` are called before anything else.
- **Data handling:** pandas DataFrames and groupby; plotly charts.

## Key idea: how Streamlit works

Every click **re-runs the whole script from top to bottom**. So anything that must survive a click lives in
`st.session_state`. We store the latest assessment in `st.session_state.farm_analysis`, and the pages just read it.
That is why you can run an assessment on the Dashboard and then see it on the Weather page.

## Code walkthrough

**`run_assessment(location_name, crop_name)`** (`ui/analysis.py`): the heart of the app.
1. Clear the old error. Strip spaces from the text.
2. Try `parse_coordinates(text)`. If it is a coordinate pair, skip the search. If it raises `ValueError` (outside Nigeria), remember the message.
3. If it is not coordinates, `validate_location_name(text)`; any problem message stops the function.
4. `get_crop(crop_name)`: `None` means an unsupported crop → error.
5. Inside `st.spinner`, create `WeatherClient`, search (or build the location dictionary from coordinates), get the weather. If either returns `None`, show `client.last_error`.
6. Create `PlantingAdvisor(crop, weather)` and store `recommendations` and `details` in session state.
7. A broad `except Exception` is the last safety net so the app never shows a Python traceback.

**`hourly_frame(weather)`**: turns the forecast dictionary into a pandas DataFrame with columns Time, Temperature, Rainfall,
RainProb, Soil. It pads shorter lists with `None` so columns always match.

**`weather_summary(frame, crop)`**: computes the KPI numbers: temperature now, rain in the next 24 hours, peak rain chance,
and the **temperature fit**: the percentage of forecast hours where the temperature is between the crop's minimum and maximum
(`((temps >= min) & (temps <= max)).mean() * 100`).

**`forecast_chart`**: plotly figure with two y-axes (`make_subplots(secondary_y=True)`): rainfall bars on the left, temperature line
on the right, and a green rectangle for the crop's ideal temperature range. The rain axis starts at zero and shows
"No rain forecast" when it is dry.

**`outlook_gauge`**: a plotly gauge with red, amber and green zones.

**`show_season_cards`**: three cards (planting window, irrigation, pest watch) and a full-width table of day ratings, all reading `analysis["details"]`.

**The CSS block** (`apply_theme` in `ui/theme.py`): `st.markdown("<style>...", unsafe_allow_html=True)` changes colours, KPI tiles, hero banner and chips.
`render_html` removes indentation so Streamlit does not treat our HTML as a code block.

**Pages**: each `page_...()` function reads `st.session_state.farm_analysis`. If it is empty we show `empty_state`.

## Show it live

1. Dashboard → Kano/Maize → **Get assessment**. Walk through KPIs, chart, gauge, "What to do", the three cards.
2. Change to Rice → run again → numbers change.
3. Enter `9.61, 6.55` → works with coordinates. Enter `J0s!!` → rejected.
4. Weather page → the tabs; move the day slider.
5. Crop Advisor → "Compare crops" and sort.

## Questions you may be asked

1. **Why does the app use `session_state`?** Streamlit reruns the script on every click; session state remembers data between runs.
2. **What is a DataFrame?** A table in pandas: rows and columns, good for filtering and grouping.
3. **How is the temperature fit calculated?** Share of forecast hours inside the crop's temperature range; it ignores rain, soil and variety.
4. **Why two y-axes on the chart?** Rainfall (mm) and temperature (°C) have different scales.
5. **Why `unsafe_allow_html=True`?** Streamlit blocks raw HTML by default; we use it for our own styled cards. We escape user text with `html.escape`.
6. **What happens when the weather service is down?** `run_assessment` shows the message from `client.last_error`.
7. **Why catch `Exception` in `run_assessment`?** As a last safety net so users see a message, not a crash.
8. **How do pages know what the user selected?** The sidebar `st.radio` returns the page name; `if/elif` chooses which block runs.
9. **What does `st.spinner` do?** Shows a loading message while the code inside runs.
10. **How would you add a new page?** Create `ui/page_new.py` with a `page_new()` function, add its name to `PAGES` in `ui/sidebar.py`, and add it to `PAGE_FUNCTIONS` in `app.py`.

## Make it yours

1. **Add a KPI tile** for "Hottest hour in the next 24 hours" using `weather_summary`.
2. **Add a chart** of rain probability to the Weather page (a new tab with `px.line`).
3. **Add a "Compare two locations" box** on the Dashboard that runs two assessments and shows the two fit percentages side by side.

## 60-second script

"I built the main interface. The user picks a place and a crop; I validate the input with regular expressions, call the weather client and the
planting advisor, and store the result in Streamlit's session state so every page can use it. The Dashboard shows key numbers, a combined rainfall and temperature chart
with the crop's ideal range shaded, a temperature-fit gauge, and cards for the planting window, irrigation and pest watch. Every error is caught and shown in
plain language. The Weather and Crop Advisor pages reuse the same stored assessment."
