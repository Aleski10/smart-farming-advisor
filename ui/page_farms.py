"""My Farms page: new plan, saved plans, activity log (Part 7)."""

from datetime import date

import streamlit as st

from modules.crop import CROP_DATABASE, get_crop
from modules.farm_storage import FarmStorage
from modules.planting_calendar import PlantingCalendar
from ui.components import hero
from ui.farms import show_activity_log, show_reminders, show_saved_plans
from utils.validators import validate_location_name


def page_farms():
    analysis = st.session_state.farm_analysis

    hero(analysis)

    tab_new, tab_saved, tab_log = st.tabs(["New plan", "Saved plans", "Activity log"])

    with tab_new:
        with st.form("farm_plan_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                farmer_name = st.text_input("Farmer's name")
                plot_name = st.text_input(
                    "Plot name (optional)", placeholder="e.g. Back field"
                )
                farm_location = st.text_input(
                    "Farm location", placeholder="e.g. Jos, Plateau State"
                )
            with c2:
                farm_crop = st.selectbox(
                    "Crop to plant",
                    options=list(CROP_DATABASE.keys()),
                    format_func=lambda item: item.title(),
                )
                farm_size = st.number_input(
                    "Farm size (hectares)", min_value=0.1, value=1.0, step=0.1
                )
                planting_date = st.date_input(
                    "Planned planting date", value=date.today()
                )
            save_plan = st.form_submit_button(
                "Save farm plan", type="primary", width="stretch"
            )

        if save_plan:
            problem = validate_location_name(farm_location)
            if not farmer_name.strip():
                st.error("Enter the farmer's name.")
            elif problem:
                st.error(problem)
            else:
                try:
                    crop = get_crop(farm_crop)
                    calendar = PlantingCalendar().generate_schedule(
                        crop, planting_date.isoformat()
                    )
                    FarmStorage().save_plan(
                        {
                            "farmer_name": farmer_name.strip(),
                            "plot_name": plot_name.strip(),
                            "location": farm_location.strip(),
                            "crop": farm_crop,
                            "farm_size": farm_size,
                            "planting_date": planting_date.isoformat(),
                            "season_calendar": [
                                {"activity": a["activity"], "date": a["date"].isoformat()}
                                for a in calendar
                            ],
                        }
                    )
                    st.success("Farm plan saved with its season calendar. Find it in “Saved plans”.")
                except Exception as error:
                    st.error(f"The plan couldn't be saved: {error}")

    with tab_saved:
        show_reminders()
        st.divider()
        show_saved_plans()

    with tab_log:
        show_activity_log()
