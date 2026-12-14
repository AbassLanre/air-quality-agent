from datetime import timedelta

import pandas as pd
import streamlit as st

from components.badge import level_badge
from config import LEVEL_ORDER, LEVEL_PHRASES, POLLUTANT_NAMES
from helpers import today_london


def _worst_level(levels):
    """The most serious level of the day, printed exactly as it is in the file."""

    def rank(level):
        return LEVEL_ORDER.index(level) if level in LEVEL_ORDER else -1

    return max(levels, key=rank)


def _merge_notes(pairs, n_rows):
    """Turn (pollutant, note) pairs into as few lines as possible.

    A note can hold several parts joined by "; ". A part that is the same for several
    pollutants (apart from the pollutant's own name) is written once. A part shared by
    every pollutant on the card needs no pollutant label in front of it.
    """
    groups = {}  # part with the pollutant swapped for {p} -> pollutants that have it
    for pollutant, note in pairs:
        for part in str(note).split("; "):
            key = part.strip().replace(pollutant, "{p}")
            if key and pollutant not in groups.setdefault(key, []):
                groups[key].append(pollutant)

    lines = []  # [pollutants, text]; parts with the same pollutants share a line
    for key, pollutants in groups.items():
        text = key.replace("{p}", ", ".join(pollutants))
        if lines and lines[-1][0] == pollutants:
            lines[-1][1] += "; " + text
        else:
            lines.append([pollutants, text])

    out = []
    for pollutants, text in lines:
        if len(pollutants) == n_rows and n_rows > 1:
            out.append(text[0].upper() + text[1:])
        else:
            names = ", ".join(POLLUTANT_NAMES.get(p, p) for p in pollutants)
            out.append(f"{names}: {text}")
    return out


def _show_notes(rows):
    """Forecast notes straight from the file, with repeated notes shown once."""
    if rows.empty:
        return
    noted = rows.dropna(subset=["note"])
    pairs = list(zip(noted["pollutant"], noted["note"]))
    for line in _merge_notes(pairs, len(rows)):
        st.caption(line)


def _show_day(label, day_date, rows):
    with st.container(border=True):
        st.markdown(f"**{label}**")
        st.caption(day_date.strftime("%A %d %B %Y"))

        levels = rows["likely_level"].dropna() if not rows.empty else []
        if len(levels) == 0:
            st.write("No forecast yet")
            _show_notes(rows)
            return

        level = _worst_level(levels)
        phrase = LEVEL_PHRASES.get(level, "")
        st.markdown(
            f"Forecast level: {level_badge(level)}"
            + (f" &nbsp;{phrase}" if phrase else ""),
            unsafe_allow_html=True,
        )

        # The deciding pollutant is the one that is highest against the past year.
        percentiles = rows["predicted_percentile"]
        if percentiles.notna().any():
            top = rows.loc[percentiles.idxmax()]
            name = POLLUTANT_NAMES.get(top["pollutant"], top["pollutant"])
            st.write(
                f"**{name}:** {top['predicted_ugm3']:.1f} µg/m³, "
                f"give or take {top['typical_error_ugm3']:.1f}. "
                f"Higher than on {top['predicted_percentile']:.0f} in every 100 days this year."
            )

        _show_notes(rows)


def show_forecast_cards(forecast):
    st.subheader("Forecast")

    if forecast is None or forecast.empty:
        st.info(
            "The forecast is not available right now. "
            "The measured figures below still load."
        )
        return

    forecast = forecast.copy()
    forecast["target_date"] = pd.to_datetime(forecast["target_date"]).dt.date

    today = today_london()
    tomorrow = today + timedelta(days=1)

    left, right = st.columns(2)
    with left:
        _show_day("Today", today, forecast[forecast["target_date"] == today])
    with right:
        _show_day("Tomorrow", tomorrow, forecast[forecast["target_date"] == tomorrow])

    st.caption(
        "Levels compare a day with London's past year. "
        "They are not the official UK air quality index."
    )