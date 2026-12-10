from datetime import timedelta

import pandas as pd
import streamlit as st

from loaders import (
    load_summary,
    load_report,
    load_forecast,
    load_daily,
    load_backtest,
    parse_report,
)
from components.stale_banner import show_stale_banner
from components.forecast_cards import show_forecast_cards
from components.forecast_chart import show_forecast_chart
from components.forecast_accuracy import show_forecast_accuracy
from components.ask_agent import show_ask_agent
from components.headline import show_headline
from components.weather_strip import show_weather_strip
from components.weather_links import show_weather_links
from components.daily_pattern import show_daily_pattern
from components.data_issues import show_data_issues
from helpers import today_london

st.set_page_config(
    page_title="London air quality",
    page_icon="🌫️",
    layout="wide",
)

title_col, refresh_col = st.columns([5, 1], vertical_alignment="bottom")
with title_col:
    st.title("London air quality")
with refresh_col:
    # Downloads are remembered for an hour; this fetches the files again now.
    if st.button("Refresh data", help="Download the latest files again"):
        st.cache_data.clear()
        st.rerun()

summary = load_summary()
forecast = load_forecast()
daily = load_daily()
backtest = load_backtest()
report_info = parse_report(load_report())

summary_ok = summary is not None and not summary.empty

# --- Forecast first -----------------------------------------------------
show_stale_banner(forecast, summary if summary_ok else None)
show_forecast_cards(forecast)
show_forecast_chart(forecast, daily)

show_ask_agent()

# --- Yesterday, measured ------------------------------------------------
measured_day = None
if summary_ok:
    measured_day = pd.to_datetime(summary["date"].iloc[0]).date()

is_estimate = summary_ok and "data_note" in summary and summary["data_note"].notna().any()

if is_estimate:
    # Never call an estimate "measured".
    st.header(f"{measured_day.day} {measured_day:%B %Y}: estimated, not measured")
elif measured_day is None or measured_day == today_london() - timedelta(days=1):
    st.header("Yesterday, measured")
else:
    # Never call an older day "yesterday".
    st.header(f"Latest measured day: {measured_day.day} {measured_day:%B %Y}")

if summary_ok:
    show_headline(summary)
    show_weather_strip(summary)
    show_data_issues(summary, report_info)
else:
    st.error(
        "Couldn't load yesterday's measured figures. This is usually a "
        "temporary connection problem."
    )
    if st.button("Try again"):
        st.cache_data.clear()
        st.rerun()

# --- Evidence -----------------------------------------------------------
with st.expander("Evidence"):
    show_forecast_accuracy(backtest)

    if summary_ok:
        show_weather_links(summary)
        show_daily_pattern(summary)

    st.subheader("Source data")
    tab_summary, tab_forecast, tab_backtest = st.tabs(
        ["summary.csv", "forecast.csv", "backtest.csv"]
    )
    for tab, table in (
        (tab_summary, summary),
        (tab_forecast, forecast),
        (tab_backtest, backtest),
    ):
        with tab:
            if table is None or table.empty:
                st.info("This file could not be loaded.")
            else:
                st.dataframe(table, hide_index=True)

made_on = (
    forecast["made_on"].iloc[0]
    if forecast is not None and not forecast.empty
    else None
)
measured_date = summary["date"].iloc[0] if summary_ok else None

footer = []
if made_on:
    footer.append(f"Forecast made on {made_on}.")
if measured_date:
    footer.append(f"Measured figures are for {measured_date}.")
footer.append(
    "The data is refreshed before 06:00 and 12:00 UTC and can be late. "
    "Nothing on this page is live."
)
st.caption(" ".join(footer))