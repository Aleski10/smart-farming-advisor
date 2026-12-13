"""Sidebar menu and active-assessment box (Part 7)."""

from html import escape

import streamlit as st

from ui.components import render_html


PAGES = [
    "🏠 Dashboard",
    "🌦️ Weather",
    "🌱 Crop Advisor",
    "🚜 My Farms",
    "🤖 AI Assistant",
]


def render_sidebar():
    """Draw the sidebar and return the chosen page name."""
    analysis = st.session_state.farm_analysis

    with st.sidebar:
        st.markdown("## 🌱 SmartFarm")
        st.caption("Farming insights for better decisions")
        st.divider()

        page = st.radio(
            "Menu",
            [
                "🏠 Dashboard",
                "🌦️ Weather",
                "🌱 Crop Advisor",
                "🚜 My Farms",
                "🤖 AI Assistant",
            ],
            label_visibility="collapsed",
        )

        st.divider()
        if analysis:
            render_html(
                f"""
                <div class="side-status">
                    <b>Active assessment</b><br>
                    {escape(analysis['crop'].name)} in
                    {escape(analysis['location'].get('name', 'your location'))}
                </div>
                """
            )
            if st.button("Clear assessment"):
                st.session_state.farm_analysis = None
                st.session_state.ai_explanation = None
                st.rerun()
        else:
            st.caption("No assessment yet. Start on the Dashboard.")
        st.divider()
        st.caption("Built for Nigerian farming conditions")
    return page
