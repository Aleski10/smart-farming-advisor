"""Weather page (Part 6)."""

import plotly.express as px
import streamlit as st

from ui.analysis import hourly_frame, weather_summary
from ui.charts import daily_summary, forecast_chart, style_figure
from ui.components import empty_state, hero, kpi, show_alerts
from ui.theme import LEAF, RAIN


def page_weather():
    analysis = st.session_state.farm_analysis

    hero(analysis)
    if not analysis:
        empty_state("Run an assessment to see the forecast for your farm.")
    else:
        crop = analysis["crop"]
        frame = hourly_frame(analysis["weather"])
        if frame.empty:
            st.warning("The forecast came back without hourly data. Try again from the Dashboard.")
        else:
            stats = weather_summary(frame, crop)
            k1, k2, k3 = st.columns(3)
            with k1:
                kpi("Temperature now", f"{stats['temp_now']} °C", "", "kpi-sun")
            with k2:
                kpi("Rain, next 24 hours", f"{stats['rain_24h']:.1f} mm", "", "kpi-rain")
            with k3:
                kpi("Rain, full forecast", f"{stats['rain_total']:.1f} mm", "", "kpi-rain")
            st.write("")

            tab_fc, tab_day, tab_alert, tab_soil = st.tabs(
                ["Forecast", "Day by day", "Alerts", "Soil moisture"]
            )

            with tab_fc:
                days = sorted(frame["Time"].dt.date.unique())
                if len(days) > 1:
                    start, end = st.select_slider(
                        "Days to show",
                        options=days,
                        value=(days[0], days[-1]),
                        format_func=lambda d: d.strftime("%a %d %b"),
                    )
                    view = frame[(frame["Time"].dt.date >= start) & (frame["Time"].dt.date <= end)]
                else:
                    view = frame
                st.plotly_chart(forecast_chart(view, crop), width="stretch")

            with tab_day:
                daily = daily_summary(frame)
                chart = px.bar(
                    daily, x="Date", y="Rain",
                    labels={"Rain": "Rainfall (mm)"},
                    title="Daily rainfall", color_discrete_sequence=[RAIN],
                )
                st.plotly_chart(style_figure(chart, 320), width="stretch")
                st.dataframe(
                    daily.rename(
                        columns={
                            "Avg_temp": "Average (°C)",
                            "Min_temp": "Lowest (°C)",
                            "Max_temp": "Highest (°C)",
                            "Rain": "Rainfall (mm)",
                        }
                    ).round(1),
                    hide_index=True, width="stretch",
                )

            with tab_alert:
                show_alerts(analysis["weather"])

            with tab_soil:
                soil = frame["Soil"].dropna()
                if soil.empty:
                    st.info("Soil moisture isn't included in this forecast.")
                else:
                    st.metric("Topsoil moisture (0–1 cm), now", f"{soil.iloc[0]:.3f}")
                    line = px.line(
                        frame.dropna(subset=["Soil"]), x="Time", y="Soil",
                        title="Topsoil moisture forecast",
                        labels={"Soil": "Moisture"}, color_discrete_sequence=[LEAF],
                    )
                    st.plotly_chart(style_figure(line, 320), width="stretch")
                    st.caption(
                        "This is a modelled estimate from the weather service. "
                        "Your field may differ."
                    )
