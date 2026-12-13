"""Farm plans, reminders and the activity log (Part 7)."""

from datetime import date
from html import escape

import pandas as pd
import plotly.express as px
import streamlit as st

from modules.crop import get_crop
from modules.farm_log_store import ACTIVITY_TYPES, FarmLogStore
from modules.farm_storage import FarmStorage
from modules.planting_calendar import PlantingCalendar
from ui.components import kpi, render_html
from ui.theme import LEAF


def days_until(iso_text):
    try:
        return (date.fromisoformat(iso_text) - date.today()).days
    except (TypeError, ValueError):
        return None


def timing_chip(days):
    if days is None:
        return ""
    if days < 0:
        return f'<span class="chip chip-low">Planted {abs(days)} days ago</span>'
    if days == 0:
        return '<span class="chip chip-good">Plant today</span>'
    if days <= 14:
        return f'<span class="chip chip-mid">In {days} days</span>'
    return f'<span class="chip chip-good">In {days} days</span>'


def schedule_chart(schedule):
    rows = [
        {
            "Activity": item["activity"],
            "Start": pd.to_datetime(item["date"]),
            "Finish": pd.to_datetime(item["date"]) + pd.Timedelta(days=1),
        }
        for item in schedule
    ]
    frame = pd.DataFrame(rows)
    fig = px.timeline(
        frame, x_start="Start", x_end="Finish", y="Activity",
        color_discrete_sequence=[LEAF],
    )
    fig.update_yaxes(autorange="reversed", title="")
    fig.update_xaxes(title="")
    fig.update_layout(
        template="plotly_white", height=60 + 42 * len(rows),
        margin=dict(l=10, r=10, t=10, b=10), paper_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
    )
    return fig


def show_saved_plans():
    plans = FarmStorage().load_plans()

    if not plans:
        st.info("No farm plans yet. Use the “New plan” tab to add your first one.")
        return

    upcoming = [p for p in plans if (days_until(p.get("planting_date")) or -1) >= 0]
    total_area = sum(float(p.get("farm_size", 0) or 0) for p in plans)

    c1, c2, c3 = st.columns(3)
    with c1:
        kpi("Farm plans", len(plans), "saved")
    with c2:
        kpi("Total area", f"{total_area:.1f} ha", "across all plans", "kpi-sun")
    with c3:
        kpi("Upcoming plantings", len(upcoming), "from today", "kpi-rain")

    st.write("")
    f1, f2 = st.columns([1, 1])
    search = f1.text_input("Search by farmer or location", placeholder="Type to filter")
    crops_in_use = sorted({str(p["crop"]).lower() for p in plans})
    crop_filter = f2.multiselect(
        "Filter by crop", crops_in_use, format_func=lambda c: c.title()
    )

    matches = [
        (index, plan) for index, plan in enumerate(plans)
        if (not search
            or search.lower() in plan["farmer_name"].lower()
            or search.lower() in plan["location"].lower()
            or search.lower() in str(plan.get("plot_name", "")).lower())
        and (not crop_filter or str(plan["crop"]).lower() in crop_filter)
    ]
    if not matches:
        st.warning("No plans match those filters.")
        return

    for index, plan in matches:
        with st.container(border=True):
            top_l, top_r = st.columns([3, 1])
            plot = plan.get("plot_name")
            top_l.markdown(
                f"**{escape(plan['farmer_name'])}**"
                f"{' · ' + escape(plot) if plot else ''} · "
                f"{str(plan['crop']).title()} · {plan['farm_size']} ha · "
                f"{escape(plan['location'])}"
            )
            top_r.markdown(
                timing_chip(days_until(plan["planting_date"])), unsafe_allow_html=True
            )
            crop = get_crop(str(plan["crop"]))
            with st.expander(f"Season calendar (planting {plan['planting_date']})"):
                if crop:
                    schedule = PlantingCalendar().generate_schedule(
                        crop, plan["planting_date"]
                    )
                    st.plotly_chart(
                        schedule_chart(schedule), width="stretch",
                        key=f"schedule_{index}",
                    )
                    table = pd.DataFrame(
                        {
                            "Activity": [a["activity"] for a in schedule],
                            "Date": [a["date"].strftime("%d %B %Y") for a in schedule],
                        }
                    )
                    st.dataframe(table, hide_index=True, width="stretch")
                    b1, b2 = st.columns(2)
                    b1.download_button(
                        "Download calendar (CSV)", table.to_csv(index=False),
                        file_name=f"season_calendar_{index + 1}.csv", key=f"csv_{index}",
                    )
                    if b2.button("Delete this plan", key=f"del_{index}"):
                        st.session_state.confirm_delete = index
                    if st.session_state.get("confirm_delete") == index:
                        st.warning("Delete this plan? This can't be undone.")
                        y, n = st.columns(2)
                        if y.button("Yes, delete", key=f"yes_{index}", type="primary"):
                            FarmStorage().delete_plan(index)
                            st.session_state.confirm_delete = None
                            st.rerun()
                        if n.button("Cancel", key=f"no_{index}"):
                            st.session_state.confirm_delete = None
                            st.rerun()
                else:
                    st.warning("This crop is no longer in the crop database.")


def plot_label(plan):
    where = plan.get("plot_name") or plan.get("location", "")
    return f"{plan['farmer_name']} · {where} · {str(plan['crop']).title()}"


def show_reminders(within_days=7):
    reminders = PlantingCalendar().reminders(FarmStorage().load_plans(), within_days=within_days)
    st.markdown(f"#### Farm tasks in the next {within_days} days")
    if not reminders:
        st.caption("Nothing due. Saved farm plans show their planting, weeding and harvest dates here.")
        return
    for item in reminders:
        days_left = item["days_left"]
        if days_left < 0:
            when, chip = f"{abs(days_left)} day(s) ago", "chip-low"
        elif days_left == 0:
            when, chip = "today", "chip-good"
        else:
            when, chip = f"in {days_left} day(s)", "chip-mid"
        render_html(
            f'<div class="rec"><span class="chip {chip}">{when}</span> &nbsp; '
            f'<b>{escape(item["activity"])}</b> · {item["date"].strftime("%a %d %b")} · '
            f'{escape(item["farmer"])}, {escape(item["plot"])} ({escape(item["crop"])})</div>'
        )


def show_activity_log():
    plans = FarmStorage().load_plans()
    if not plans:
        st.info("Create a farm plan first, then log what you do on each plot here.")
        return

    store = FarmLogStore()
    labels = [plot_label(p) for p in plans]

    with st.form("activity_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            plot = st.selectbox("Farm plot", labels)
            activity = st.selectbox("Activity", ACTIVITY_TYPES)
        with c2:
            done_on = st.date_input("Date done", value=date.today())
            notes = st.text_area(
                "Notes (optional)", height=100,
                placeholder="e.g. Weeded the whole plot. 12 mm of rain overnight.",
            )
        logged = st.form_submit_button("Log activity", type="primary", width="stretch")

    if logged:
        try:
            store.add_entry(plot, activity, done_on.isoformat(), notes)
            st.success("Activity logged.")
        except ValueError as error:
            st.error(str(error))
        except OSError as error:
            st.error(f"The log couldn't be saved: {error}")

    logs = store.load_logs()
    st.markdown("#### Activity history")
    if not logs:
        st.caption("Nothing logged yet.")
        return

    pick = st.selectbox("Show plot", ["All plots"] + sorted({e["plot"] for e in logs}))
    shown = [e for e in logs if pick == "All plots" or e["plot"] == pick]
    shown.sort(key=lambda e: e["date"], reverse=True)

    table = pd.DataFrame(
        {
            "Date": [e["date"] for e in shown],
            "Plot": [e["plot"] for e in shown],
            "Activity": [e["activity"] for e in shown],
            "Notes": [e.get("notes", "") for e in shown],
            "Rain noted (mm)": [
                ", ".join(f"{v:g}" for v in e.get("rain_mm_noted", [])) for e in shown
            ],
            "Temp noted (°C)": [
                ", ".join(f"{v:g}" for v in e.get("temp_c_noted", [])) for e in shown
            ],
        }
    )
    st.dataframe(table, hide_index=True, width="stretch")
    d1, d2 = st.columns([1, 1])
    d1.download_button(
        "Download log as CSV", table.to_csv(index=False), file_name="farm_activity_log.csv"
    )
    with d2.expander("Remove an entry"):
        options = {f"{e['date']} · {e['activity']} · {e['plot']}": e["id"] for e in shown}
        choice = st.selectbox("Entry", list(options.keys()))
        if st.button("Delete entry"):
            store.delete_entry(options[choice])
            st.rerun()
