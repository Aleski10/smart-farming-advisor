"""Crop Advisor page (Part 6)."""

import pandas as pd
import plotly.express as px
import streamlit as st

from modules.crop import CROP_DATABASE, get_crop
from ui.analysis import hourly_frame, outlook_label, weather_summary
from ui.charts import outlook_gauge, style_figure
from ui.components import empty_state, hero, kpi, render_html, show_recommendations
from ui.theme import LEAF


def page_crops():
    analysis = st.session_state.farm_analysis

    hero(analysis)

    tab_advice, tab_compare = st.tabs(["Advice for my crop", "Compare crops"])

    with tab_advice:
        if not analysis:
            empty_state("Run an assessment to get advice for a crop.")
        else:
            crop = analysis["crop"]
            frame = hourly_frame(analysis["weather"])
            stats = weather_summary(frame, crop)

            c1, c2, c3, c4 = st.columns(4)
            with c1:
                kpi("Lowest suitable temperature", f"{crop.min_temperature} °C")
            with c2:
                kpi("Highest suitable temperature", f"{crop.max_temperature} °C", "", "kpi-sun")
            with c3:
                kpi("Growth period", f"{crop.growth_duration} days")
            with c4:
                kpi("Water need", str(crop.water_requirement).title(), "", "kpi-rain")

            st.write("")
            left, right = st.columns([1.5, 1])
            with left:
                st.markdown("#### Advice from the forecast")
                show_recommendations(analysis["recommendations"])
            with right:
                with st.container(border=True):
                    st.markdown("#### Temperature fit")
                    st.plotly_chart(
                        outlook_gauge(stats.get("fit")), width="stretch"
                    )
                    label, chip_class = outlook_label(stats.get("fit"))
                    render_html(f'<span class="chip {chip_class}">{label}</span>')

            st.caption(
                "Temperature ranges and growth periods are general reference values. "
                "Real results depend on variety, soil, season and farm management."
            )

    with tab_compare:
        rows = []
        for key in CROP_DATABASE.keys():
            item = get_crop(key)
            if item:
                rows.append(
                    {
                        "Crop": item.name,
                        "Min °C": item.min_temperature,
                        "Max °C": item.max_temperature,
                        "Growth (days)": item.growth_duration,
                        "Water need": str(item.water_requirement).title(),
                    }
                )
        table = pd.DataFrame(rows)
        if table.empty:
            st.info("No crops are available in the database.")
        else:
            sort_by = st.selectbox("Sort by", ["Crop", "Growth (days)", "Min °C", "Max °C"])
            table = table.sort_values(sort_by).reset_index(drop=True)
            st.dataframe(table, hide_index=True, width="stretch")
            bars = px.bar(
                table, x="Crop", y="Growth (days)",
                title="Days from planting to harvest",
                color_discrete_sequence=[LEAF],
            )
            st.plotly_chart(style_figure(bars, 320), width="stretch")
