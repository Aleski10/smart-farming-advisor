"""Small reusable pieces: KPI tiles, hero banner, alerts, season cards (Part 6)."""

from html import escape

import pandas as pd
import streamlit as st

from modules.weather_alerts import WeatherAlerts


def render_html(markup):
    """Render HTML without Streamlit treating indentation as a code block."""
    st.markdown("".join(line.strip() for line in markup.splitlines()), unsafe_allow_html=True)


def kpi(label, value, sub="", tone=""):
    render_html(
        f'<div class="kpi {tone}">'
        f'<div class="kpi-label">{escape(str(label))}</div>'
        f'<div class="kpi-value">{escape(str(value))}</div>'
        f'<div class="kpi-sub">{escape(str(sub))}</div>'
        f"</div>"
    )


def hero(analysis):
    if analysis:
        loc = escape(analysis["location"].get("name", "your location"))
        crop = escape(analysis["crop"].name)
        pills = f'<span class="pill">📍 {loc}</span><span class="pill">🌾 {crop}</span>'
        line = "Your latest assessment is below. Switch crops or locations any time."
    else:
        pills = ""
        line = "Check the forecast for your farm and get planting guidance in under a minute."
    render_html(
        f"""
        <div class="hero">
            <h1>Smart Farming Advisor</h1>
            <p>{line}</p>
            <div class="hero-meta">{pills}</div>
        </div>
        """
    )


def empty_state(message):
    st.info(message)
    st.caption("Open the Dashboard from the menu on the left to get started.")


def show_recommendations(recommendations):
    if not recommendations:
        st.info("No recommendations were generated for this forecast.")
        return
    for item in recommendations:
        render_html(f'<div class="rec">{escape(str(item))}</div>')


def show_alerts(weather):
    alerts = WeatherAlerts().generate_alerts(weather)
    if not alerts:
        st.success("No weather alerts for this forecast.")
        return
    for alert in alerts:
        upper = alert.upper()
        if "WARNING" in upper:
            st.error(alert)
        elif "ADVISORY" in upper:
            st.warning(alert)
        else:
            st.success(alert)


RATING_CHIP = {"Good": "chip-good", "Fair": "chip-mid", "Poor": "chip-low"}
LEVEL_CHIP = {"Low": "chip-good", "Moderate": "chip-mid", "High": "chip-low"}


def show_season_cards(details):
    """Planting window, irrigation need and pest watch for the active assessment."""
    st.markdown("#### Planting window, water and pest watch")
    c1, c2, c3 = st.columns(3)

    with c1:
        with st.container(border=True):
            st.markdown("**Best planting window**")
            window = details.get("window")
            if window and window["irrigation_only"]:
                render_html('<span class="chip chip-mid">Dry week: irrigation needed</span>')
                st.write(
                    "No rain-fed planting window this week. Plant only if you can "
                    f"irrigate. Mildest days: **{window['label']}**."
                )
            elif window:
                chip = "chip-good" if window["quality"] == "Good" else "chip-mid"
                render_html(f'<span class="chip {chip}">{window["quality"]} conditions</span>')
                st.markdown(f"#### {window['label']}")
            else:
                render_html('<span class="chip chip-low">No suitable day</span>')
                st.write("No day in the next 7 days suits this crop.")

    with c2:
        with st.container(border=True):
            st.markdown("**Irrigation need**")
            irrigation = details.get("irrigation") or {}
            level = irrigation.get("level", "Unknown")
            render_html(f'<span class="chip {LEVEL_CHIP.get(level, "chip-mid")}">{level}</span>')
            st.write(irrigation.get("message", ""))

    with c3:
        with st.container(border=True):
            st.markdown("**Pest and disease watch**")
            pests = details.get("pests") or {}
            st.write(f"**{pests.get('level', '')}.** {pests.get('reason', '')}")
            for name in pests.get("watch_for", []):
                st.write(f"• {name}")
            st.caption("General risks for these conditions, not reports of outbreaks.")

    days = details.get("days") or []
    if days:
        with st.expander("Day-by-day planting ratings"):
            table = pd.DataFrame(
                {
                    "Day": [pd.to_datetime(d["date"]).strftime("%a %d %b") for d in days],
                    "Rating": [d["rating"] for d in days],
                    "Rain (mm)": [round(d["rain"], 1) for d in days],
                    "Avg °C": [round(d["avg_temp"], 1) for d in days],
                    "Why": [d["reason"] for d in days],
                }
            )
            st.dataframe(table, hide_index=True, width="stretch")
