"""Turns a location and crop into a stored assessment (Part 6)."""

import pandas as pd
import streamlit as st

from modules.crop import get_crop
from modules.planting_advisor import PlantingAdvisor
from modules.weather_client import WeatherClient
from utils.validators import parse_coordinates, validate_location_name


def hourly_frame(weather):
    """Return the hourly forecast as a DataFrame, tolerant of missing fields."""
    hourly = (weather or {}).get("hourly", {}) or {}
    times = hourly.get("time", []) or []
    if not times:
        return pd.DataFrame()
    n = len(times)

    def column(name):
        values = list(hourly.get(name, []) or [])[:n]
        return values + [None] * (n - len(values))

    return pd.DataFrame(
        {
            "Time": pd.to_datetime(times),
            "Temperature": column("temperature_2m"),
            "Rainfall": column("precipitation"),
            "RainProb": column("precipitation_probability"),
            "Soil": column("soil_moisture_0_to_1cm"),
        }
    )


def first_value(series):
    clean = series.dropna()
    return clean.iloc[0] if not clean.empty else None


def weather_summary(frame, crop):
    """Headline numbers used by the KPI tiles and the outlook gauge."""
    if frame.empty:
        return {}
    next_day = frame.head(24)
    temps = frame["Temperature"].dropna()
    fit = None
    if not temps.empty:
        fit = float(
            ((temps >= crop.min_temperature) & (temps <= crop.max_temperature)).mean() * 100
        )
    return {
        "temp_now": first_value(frame["Temperature"]),
        "rain_24h": float(next_day["Rainfall"].fillna(0).sum()),
        "rain_total": float(frame["Rainfall"].fillna(0).sum()),
        "max_prob": next_day["RainProb"].max() if next_day["RainProb"].notna().any() else None,
        "fit": fit,
    }


def outlook_label(fit):
    if fit is None:
        return "No data", "chip-mid"
    if fit >= 75:
        return "Favourable temperatures", "chip-good"
    if fit >= 45:
        return "Mixed temperatures", "chip-mid"
    return "Challenging temperatures", "chip-low"


def run_assessment(location_name, crop_name):
    """Fetch weather and build recommendations; results go to session state."""
    st.session_state.analysis_error = None
    location_name = (location_name or "").strip()

    problem = None
    coordinates = None
    try:
        coordinates = parse_coordinates(location_name)
    except ValueError as error:
        problem = str(error)
    if coordinates is None and problem is None:
        problem = validate_location_name(location_name)
    if problem:
        st.session_state.analysis_error = problem
        return

    crop = get_crop(crop_name)
    if crop is None:
        st.session_state.analysis_error = f"“{crop_name}” isn't a supported crop yet."
        return

    with st.spinner("Finding your location and retrieving the forecast..."):
        try:
            client = WeatherClient()
            if coordinates:
                latitude, longitude = coordinates
                location = {
                    "name": f"{latitude:.3f}, {longitude:.3f}",
                    "latitude": latitude,
                    "longitude": longitude,
                }
            else:
                location = client.search_location(location_name)
                if not location:
                    st.session_state.analysis_error = (
                        client.last_error or "That location couldn't be found."
                    )
                    return

            weather = client.get_weather(location["latitude"], location["longitude"])
            if not weather:
                st.session_state.analysis_error = (
                    client.last_error or "The forecast couldn't be retrieved. Try again."
                )
                return

            advisor = PlantingAdvisor(crop, weather)
            st.session_state.farm_analysis = {
                "location": location,
                "crop": crop,
                "weather": weather,
                "recommendations": advisor.generate_advice(),
                "details": advisor.details(),
            }
            st.session_state.ai_explanation = None
        except Exception as error:
            st.session_state.analysis_error = (
                f"The assessment couldn't be completed: {error}"
            )
