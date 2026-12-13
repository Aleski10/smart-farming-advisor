"""Smart Farming & Crop Planting Advisor: main entry point.

Run with:  streamlit run app.py
The pages live in the ui/ folder, the logic lives in modules/ and utils/.
"""
import streamlit as st

from ui.theme import apply_theme, init_session_state
from ui.sidebar import render_sidebar
from ui.page_dashboard import page_dashboard
from ui.page_weather import page_weather
from ui.page_crops import page_crops
from ui.page_farms import page_farms
from ui.page_ai import page_ai

# Must be the first Streamlit command
st.set_page_config(
    page_title="Smart Farming Advisor",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_session_state()
apply_theme()
page = render_sidebar()

PAGE_FUNCTIONS = {
    "🏠 Dashboard": page_dashboard,
    "🌦️ Weather": page_weather,
    "🌱 Crop Advisor": page_crops,
    "🚜 My Farms": page_farms,
    "🤖 AI Assistant": page_ai,
}
PAGE_FUNCTIONS[page]()

st.divider()
st.caption("Smart Farming & Crop Planting Advisor · decision-support prototype for Nigerian farmers")
