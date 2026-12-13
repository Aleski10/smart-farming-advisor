"""Design tokens, global styling and session state (Part 6)."""

import streamlit as st


FOREST = "#14382a"
LEAF = "#2f7d4f"
RAIN = "#3b82b6"
SUN = "#d98e1f"
MIST = "#f2f5f1"
INK = "#1d2b24"
MUTED = "#5f7167"

QUICK_LOCATIONS = [
    "Kano", "Kaduna", "Jos", "Abuja", "Ibadan", "Enugu",
    "Maiduguri", "Sokoto", "Makurdi", "Ilorin", "Lagos",
    "Other (type below)",
]


def init_session_state():
    for key in ("farm_analysis", "ai_explanation", "analysis_error"):
        if key not in st.session_state:
            st.session_state[key] = None


def apply_theme():
    st.markdown(
        f"""
        <style>
        .stApp {{ background-color: {MIST}; color: {INK}; }}
        .block-container {{ padding-top: 1.6rem; max-width: 1280px; }}
        h1, h2, h3, h4 {{ color: {FOREST}; letter-spacing: -0.01em; }}

        /* Sidebar */
        [data-testid="stSidebar"] {{
            background: linear-gradient(180deg, {FOREST} 0%, #1e5238 100%);
        }}
        [data-testid="stSidebar"] * {{ color: #ffffff; }}
        [data-testid="stSidebar"] .stButton > button {{
            background: rgba(255,255,255,0.10);
            border: 1px solid rgba(255,255,255,0.30);
            width: 100%;
        }}
        [data-testid="stSidebar"] .stButton > button:hover {{
            background: rgba(255,255,255,0.20);
        }}
        .side-status {{
            background: rgba(255,255,255,0.10);
            border-radius: 10px;
            padding: 10px 12px;
            font-size: 0.88rem;
            line-height: 1.45;
        }}

        /* Hero */
        .hero {{
            background: linear-gradient(120deg, {FOREST} 0%, #23623f 60%, #2f7d4f 100%);
            border-radius: 18px;
            padding: 26px 30px;
            color: #ffffff;
            margin-bottom: 18px;
        }}
        .hero h1 {{ color: #ffffff; font-size: 2rem; margin: 0 0 4px 0; }}
        .hero p {{ color: #d5e8dc; margin: 0; font-size: 1.02rem; }}
        .hero .hero-meta {{ margin-top: 14px; display: flex; gap: 10px; flex-wrap: wrap; }}
        .hero .pill {{
            background: rgba(255,255,255,0.14);
            border-radius: 999px;
            padding: 4px 14px;
            font-size: 0.88rem;
            color: #ffffff;
        }}

        /* KPI tiles */
        .kpi {{
            background: #ffffff;
            border: 1px solid #e0e8e1;
            border-left: 5px solid {LEAF};
            border-radius: 12px;
            padding: 14px 16px;
            height: 100%;
        }}
        .kpi-rain {{ border-left-color: {RAIN}; }}
        .kpi-sun {{ border-left-color: {SUN}; }}
        .kpi-label {{ color: {MUTED}; font-size: 0.84rem; }}
        .kpi-value {{ color: {FOREST}; font-size: 1.65rem; font-weight: 750; line-height: 1.2; }}
        .kpi-sub {{ color: {MUTED}; font-size: 0.8rem; margin-top: 2px; }}

        /* Content cards */
        .rec {{
            background: #ffffff;
            border: 1px solid #e0e8e1;
            border-radius: 10px;
            padding: 11px 14px;
            margin-bottom: 8px;
            line-height: 1.5;
        }}
        .chip {{
            display: inline-block;
            border-radius: 999px;
            padding: 3px 12px;
            font-size: 0.82rem;
            font-weight: 650;
        }}
        .chip-good {{ background: #dff1e4; color: #1d6b3a; }}
        .chip-mid {{ background: #fbefd2; color: #8a5a07; }}
        .chip-low {{ background: #f9dcd8; color: #9a2c20; }}

        /* Buttons and tabs */
        .stButton > button[kind="primary"],
        .stFormSubmitButton > button[kind="primary"] {{
            background: {LEAF}; border-color: {LEAF}; font-weight: 650;
        }}
        .stButton > button[kind="primary"]:hover,
        .stFormSubmitButton > button[kind="primary"]:hover {{
            background: {FOREST}; border-color: {FOREST};
        }}
        .stTabs [data-baseweb="tab"] {{ font-weight: 600; }}
        </style>
        """,
        unsafe_allow_html=True,
    )
