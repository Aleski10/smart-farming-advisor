"""Dashboard page (Part 6)."""

import streamlit as st

from modules.crop import CROP_DATABASE
from ui.analysis import hourly_frame, outlook_label, run_assessment, weather_summary
from ui.charts import forecast_chart, outlook_gauge
from ui.components import (
    hero,
    kpi,
    render_html,
    show_alerts,
    show_recommendations,
    show_season_cards,
)
from ui.farms import show_reminders
from ui.theme import QUICK_LOCATIONS


def page_dashboard():
    analysis = st.session_state.farm_analysis

    hero(analysis)

    with st.container(border=True):
        st.markdown("#### Check your farm")
        c1, c2, c3 = st.columns([1.1, 1.1, 1])
        with c1:
            choice = st.selectbox("Farm location", QUICK_LOCATIONS)
            custom = ""
            if choice.startswith("Other"):
                custom = st.text_input(
                    "Town, city or coordinates",
                    placeholder="e.g. Minna  or  9.61, 6.55",
                )
        with c2:
            crop_name = st.selectbox(
                "Crop to assess",
                options=list(CROP_DATABASE.keys()),
                format_func=lambda item: item.title(),
            )
        with c3:
            st.write("")
            st.write("")
            go_clicked = st.button(
                "Get assessment", type="primary", width="stretch"
            )

    if go_clicked:
        run_assessment(custom if choice.startswith("Other") else choice, crop_name)
        analysis = st.session_state.farm_analysis

    if st.session_state.analysis_error:
        st.error(st.session_state.analysis_error)

    if analysis:
        crop = analysis["crop"]
        frame = hourly_frame(analysis["weather"])
        stats = weather_summary(frame, crop)

        st.write("")
        k1, k2, k3, k4 = st.columns(4)
        with k1:
            temp = stats.get("temp_now")
            kpi("Temperature now", f"{temp} °C" if temp is not None else "N/A",
                f"Best for {crop.name}: {crop.min_temperature}–{crop.max_temperature} °C",
                "kpi-sun")
        with k2:
            kpi("Rain, next 24 hours", f"{stats.get('rain_24h', 0):.1f} mm",
                "forecast total", "kpi-rain")
        with k3:
            prob = stats.get("max_prob")
            kpi("Peak rain chance", f"{prob:.0f}%" if prob is not None else "N/A",
                "within 24 hours", "kpi-rain")
        with k4:
            kpi("Growth period", f"{crop.growth_duration} days", crop.name)

        st.write("")
        left, right = st.columns([1.7, 1])
        with left:
            with st.container(border=True):
                if frame.empty:
                    st.info("A forecast chart isn't available for this location.")
                else:
                    st.plotly_chart(
                        forecast_chart(frame, crop), width="stretch"
                    )
                    st.caption(
                        "The green band on the temperature axis is the range "
                        f"{crop.name} grows best in."
                    )
        with right:
            with st.container(border=True):
                st.markdown("#### Temperature fit")
                fit = stats.get("fit")
                st.plotly_chart(outlook_gauge(fit), width="stretch")
                label, chip_class = outlook_label(fit)
                render_html(f'<span class="chip {chip_class}">{label}</span>')
                st.caption(
                    "Share of forecast hours inside the crop's temperature range. "
                    "It does not account for soil, variety or season."
                )

        st.markdown("#### What to do")
        show_recommendations(analysis["recommendations"])

        show_season_cards(analysis.get("details") or {})

        with st.expander("Weather alerts for the 7-day forecast"):
            show_alerts(analysis["weather"])

        st.write("")
        show_reminders()

        st.caption(
            "These estimates come from weather data only. Also consider soil, crop "
            "variety, your local planting season and advice from an agricultural "
            "extension officer."
        )
    else:
        st.write("")
        st.info("Choose a location and crop above, then select **Get assessment**.")
