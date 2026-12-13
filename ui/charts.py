"""Plotly charts for the weather pages (Part 6)."""

import plotly.graph_objects as go
from plotly.subplots import make_subplots

from ui.theme import FOREST, INK, LEAF, RAIN, SUN


def style_figure(fig, height=360):
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=10, r=10, t=50, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", y=1.12, x=0),
        font=dict(color=INK),
        hovermode="x unified",
    )
    return fig


def forecast_chart(frame, crop=None):
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Bar(
            x=frame["Time"], y=frame["Rainfall"].fillna(0),
            name="Rainfall (mm)", marker_color=RAIN, opacity=0.75,
        ),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=frame["Time"], y=frame["Temperature"],
            name="Temperature (°C)", line=dict(color=SUN, width=2.6),
        ),
        secondary_y=True,
    )
    if crop is not None:
        fig.add_shape(
            type="rect", xref="paper", x0=0, x1=1, yref="y2",
            y0=crop.min_temperature, y1=crop.max_temperature,
            fillcolor=LEAF, opacity=0.10, line_width=0, layer="below",
        )
    style_figure(fig, 400)
    peak_rain = float(frame["Rainfall"].fillna(0).max())
    fig.update_yaxes(
        title_text="Rainfall (mm)", secondary_y=False, showgrid=False,
        range=[0, max(2.0, peak_rain * 1.25)], rangemode="tozero",
    )
    fig.update_yaxes(title_text="Temperature (°C)", secondary_y=True)
    if peak_rain == 0:
        fig.add_annotation(
            text="No rain forecast in this period", xref="paper", yref="paper",
            x=0.5, y=0.06, showarrow=False, font=dict(color=RAIN, size=13),
        )
    fig.update_layout(
        title=dict(text="Hourly rainfall and temperature", x=0, y=0.97),
        margin=dict(l=10, r=10, t=60, b=70),
        legend=dict(orientation="h", x=0, y=-0.18, yanchor="top"),
    )
    return fig


def outlook_gauge(fit):
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=fit if fit is not None else 0,
            number={"suffix": "%", "font": {"size": 38, "color": FOREST}},
            gauge={
                "axis": {"range": [0, 100], "tickvals": [0, 25, 50, 75, 100]},
                "bar": {"color": LEAF},
                "steps": [
                    {"range": [0, 45], "color": "#f4d9d4"},
                    {"range": [45, 75], "color": "#f8ecc9"},
                    {"range": [75, 100], "color": "#d9eddf"},
                ],
            },
        )
    )
    fig.update_layout(
        height=230, margin=dict(l=45, r=45, t=30, b=0), paper_bgcolor="rgba(0,0,0,0)"
    )
    return fig


def daily_summary(frame):
    daily = (
        frame.assign(Date=frame["Time"].dt.strftime("%a %d %b"))
        .groupby("Date", sort=False)
        .agg(
            Avg_temp=("Temperature", "mean"),
            Min_temp=("Temperature", "min"),
            Max_temp=("Temperature", "max"),
            Rain=("Rainfall", "sum"),
        )
        .reset_index()
    )
    return daily
