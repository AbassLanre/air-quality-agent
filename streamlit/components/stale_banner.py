import pandas as pd
import streamlit as st

from helpers import today_london


def show_stale_banner(forecast):
    """Warn if the forecast file was not made today."""
    if forecast is None or forecast.empty:
        return

    made_on = pd.to_datetime(forecast["made_on"].iloc[0]).date()

    if made_on != today_london():
        st.warning(
            f"This forecast was made on {made_on.isoformat()}. "
            "Today's has not been published yet."
        )