from datetime import timedelta

import pandas as pd
import streamlit as st

from helpers import today_london


def _estimated_days(summary):
    """True if the latest day's figures are backup estimates, not measurements."""
    return (
        summary is not None
        and not summary.empty
        and "data_note" in summary
        and summary["data_note"].notna().any()
    )


def show_stale_banner(forecast, summary=None):
    """Warn if the figures are estimates, the measurements are old, or the forecast is not today's."""
    if _estimated_days(summary):
        day = pd.to_datetime(summary["date"].iloc[0]).date()
        st.warning(
            f"London Air sent no measurements for {day.day} {day:%B %Y}. The figures for "
            "that day are estimates from the Open-Meteo air quality model, adjusted to our "
            "monitors, and the forecast starts from them. Treat both with extra caution."
        )

    if forecast is None or forecast.empty:
        return

    made_on = pd.to_datetime(forecast["made_on"].iloc[0]).date()
    today = today_london()

    # The forecast can be made today from old measurements, when London Air has sent nothing new.
    based_on = pd.to_datetime(forecast["based_on_date"].iloc[0]).date()
    if based_on < today - timedelta(days=1):
        st.warning(
            f"The latest measurements are from {based_on.day} {based_on:%B %Y}. "
            "Newer measurements have not arrived from London Air, so this forecast "
            "is out of date."
        )
        return

    if made_on != today:
        st.warning(
            f"This forecast was made on {made_on.isoformat()}. "
            "Today's has not been published yet."
        )