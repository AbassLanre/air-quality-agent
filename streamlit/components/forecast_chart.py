import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from config import POLLUTANT_COLOURS, POLLUTANT_NAMES

DAYS_SHOWN = 14


def _rgba(hex_colour, alpha):
    """Turn '#1F6F78' into 'rgba(31,111,120,0.2)' for the shaded band."""
    h = hex_colour.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{alpha})"


def show_forecast_chart(forecast, daily):
    st.subheader("Measured and forecast")

    if forecast is None or forecast.empty or daily is None or daily.empty:
        st.info(
            "The forecast chart is not available right now. "
            "The measured figures below still load."
        )
        return

    available = [p for p in POLLUTANT_NAMES if p in set(forecast["pollutant"])]
    if not available:
        st.info("The forecast has no pollutants this chart can draw.")
        return

    pollutant = st.radio(
        "Pollutant",
        available,
        format_func=lambda p: POLLUTANT_NAMES.get(p, p),
        horizontal=True,
    )

    measured = daily[daily["pollutant"] == pollutant].copy()
    measured["date"] = pd.to_datetime(measured["date"])
    measured = measured.sort_values("date").tail(DAYS_SHOWN)
    # Days London Air could not supply are backup estimates: drawn hollow, never as measurements.
    if "estimated" in measured:
        is_estimate = measured["estimated"].astype(str).str.lower().eq("true")
    else:
        is_estimate = pd.Series(False, index=measured.index)

    fc = forecast[forecast["pollutant"] == pollutant].copy()
    fc["target_date"] = pd.to_datetime(fc["target_date"])
    fc = fc.sort_values("target_date")

    if measured.empty or fc.empty:
        st.info("There is not enough data to draw this pollutant.")
        return

    colour = POLLUTANT_COLOURS.get(pollutant, "#5B6770")
    last_date = measured["date"].iloc[-1]
    last_value = measured["avg_ugm3"].iloc[-1]

    upper = fc["predicted_ugm3"] + fc["typical_error_ugm3"]
    lower = fc["predicted_ugm3"] - fc["typical_error_ugm3"]

    fig = go.Figure()

    # Shaded band: forecast plus and minus the typical error
    fig.add_trace(
        go.Scatter(
            x=list(fc["target_date"]) + list(fc["target_date"][::-1]),
            y=list(upper) + list(lower[::-1]),
            mode="lines",
            fill="toself",
            fillcolor=_rgba(colour, 0.2),
            line=dict(width=0),
            hoverinfo="skip",
            name="Typical error",
        )
    )

    # Measured days: solid line
    fig.add_trace(
        go.Scatter(
            x=measured["date"],
            y=measured["avg_ugm3"],
            mode="lines+markers",
            name="Measured",
            line=dict(color=colour, width=3),
            marker=dict(
                size=[10 if e else 7 for e in is_estimate],
                symbol=["circle-open" if e else "circle" for e in is_estimate],
                line=dict(width=2, color=colour),
            ),
            customdata=["Estimated, not measured" if e else "Measured" for e in is_estimate],
            hovertemplate="%{customdata} %{x|%a %d %b}: %{y:.1f} µg/m³<extra></extra>",
        )
    )

    # Join the last measured day to the first forecast day, only if the forecast is later
    if fc["target_date"].iloc[0] > last_date:
        fig.add_trace(
            go.Scatter(
                x=[last_date, fc["target_date"].iloc[0]],
                y=[last_value, fc["predicted_ugm3"].iloc[0]],
                mode="lines",
                line=dict(color=colour, width=2, dash="dash"),
                hoverinfo="skip",
                showlegend=False,
            )
        )

    # Forecast days: dashed line
    fig.add_trace(
        go.Scatter(
            x=fc["target_date"],
            y=fc["predicted_ugm3"],
            mode="lines+markers",
            name="Forecast",
            line=dict(color=colour, width=2, dash="dash"),
            marker=dict(size=9, symbol="diamond"),
            customdata=fc["typical_error_ugm3"],
            hovertemplate=(
                "Forecast %{x|%a %d %b}: %{y:.1f} µg/m³"
                "<br>give or take %{customdata:.1f}<extra></extra>"
            ),
        )
    )

    fig.update_xaxes(tickformat="%d %b", title="")
    fig.update_yaxes(title="µg/m³", rangemode="tozero")
    fig.update_layout(
        height=380,
        margin=dict(l=10, r=10, t=40, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig)

    st.caption(
        f"Solid line: measured daily averages for the last {DAYS_SHOWN} days. "
        f"Dashed line: forecast made on {fc['made_on'].iloc[0]}, with the "
        "typical error shaded around it."
        + (
            " Hollow circles are days London Air sent no data for: estimates from the "
            "Open-Meteo air quality model, not measurements."
            if is_estimate.any()
            else ""
        )
    )