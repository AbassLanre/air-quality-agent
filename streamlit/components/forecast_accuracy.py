import plotly.graph_objects as go
import streamlit as st

from config import POLLUTANT_NAMES

MODEL_COLOUR = "#1F6F78"
GUESS_COLOUR = "#8A97A5"


def _ahead_label(days):
    days = int(days)
    return f"{days} day ahead" if days == 1 else f"{days} days ahead"


def show_forecast_accuracy(backtest):
    st.subheader("How good is the forecast?")

    if backtest is None or backtest.empty:
        st.info(
            "The forecast accuracy figures are not available right now. "
            "The measured figures still load."
        )
        return

    leads = sorted(backtest["lead_days"].unique())
    lead = st.radio(
        "How far ahead",
        leads,
        format_func=_ahead_label,
        horizontal=True,
        key="accuracy_lead",
    )

    rows = backtest[backtest["lead_days"] == lead]
    order = [p for p in POLLUTANT_NAMES if p in set(rows["pollutant"])]
    rows = rows.set_index("pollutant").loc[order].reset_index()

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Our model",
            x=rows["pollutant"],
            y=rows["model_error_ugm3"],
            marker_color=MODEL_COLOUR,
            hovertemplate="%{x}<br>Our model: off by %{y:.1f} µg/m³<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Simple guess",
            x=rows["pollutant"],
            y=rows["persistence_error_ugm3"],
            marker_color=GUESS_COLOUR,
            hovertemplate="%{x}<br>Simple guess: off by %{y:.1f} µg/m³<extra></extra>",
        )
    )
    fig.update_layout(
        barmode="group",
        height=340,
        margin=dict(l=10, r=10, t=40, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
    )
    fig.update_xaxes(title="")
    fig.update_yaxes(title="Typical error (µg/m³)", rangemode="tozero")
    st.plotly_chart(fig)

    st.caption(
        "Typical error is how far off the forecast was on average over the test "
        "days. Lower is better. The simple guess is: the next day will be the same "
        "as the last measured day."
    )

    for _, row in rows.iterrows():
        name = POLLUTANT_NAMES.get(row["pollutant"], row["pollutant"])
        st.write(
            f"**{name}:** Caught {int(row['serious_caught'])} of "
            f"{int(row['serious_days'])} Serious days, "
            f"{int(row['false_serious'])} false alarms, over "
            f"{int(row['days_tested'])} days."
        )