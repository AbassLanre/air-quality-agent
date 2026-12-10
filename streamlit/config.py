import streamlit as st

BASE_URL = "https://raw.githubusercontent.com/abasslanre/air-quality-agent/main/data/latest"

SUMMARY_URL = f"{BASE_URL}/summary.csv"
REPORT_URL = f"{BASE_URL}/summary_report.txt"

# Official UK air quality index (DAQI): number -> colour
DAQI_COLOURS = {
    1: "#9CFF9C", 2: "#31FF00", 3: "#31CF00",
    4: "#FFFF00", 5: "#FFCF00", 6: "#FF9A00",
    7: "#FF6464", 8: "#FF0000", 9: "#990000",
    10: "#CE30FF",
}

POLLUTANT_COLOURS = {
    "NO2": "#1F6F78",
    "PM2.5": "#E07A5F",
    "PM10": "#3D5A80",
    "O3": "#B08D57",
}

# Links to the Coordinator agent. They are NOT written here, because this repo is public.
# They are read from Streamlit's secrets: the file .streamlit/secrets.toml on your own computer
# (git-ignored), or the app's Settings > Secrets box on Streamlit Community Cloud.
# A missing link is simply an empty string, and its button is hidden.
#   AGENT_URL           the published chat link anyone can open (if the university allows one)
#   AGENT_STUDIO_URL    the Coordinator's Overview page in Copilot Studio ("Test your agent")
#   AGENT_ACTIVITY_URL  the Coordinator's Activity page (every run, incl. the 08:00 daily check)
def _secret(name):
    try:
        return str(st.secrets.get(name, "")).strip()
    except Exception:  # no secrets file at all
        return ""


AGENT_URL = ""
AGENT_STUDIO_URL = "https://copilotstudio.microsoft.com/environments/Default-e757cfdd-1f35-4457-af8f-7c9c6b1437e3/bots/efecccb9-6ce3-f111-84e8-0022489e7eb6/overview"
AGENT_ACTIVITY_URL = "https://copilotstudio.microsoft.com/environments/Default-e757cfdd-1f35-4457-af8f-7c9c6b1437e3/bots/efecccb9-6ce3-f111-84e8-0022489e7eb6/activity"


# Forecast files
FORECAST_URL = f"{BASE_URL}/forecast.csv"
DAILY_URL = f"{BASE_URL}/daily.csv"
BACKTEST_URL = f"{BASE_URL}/backtest.csv"

# Used to decide what "today" is for the stale banner and the Today/Tomorrow cards
TIMEZONE = "Europe/London"

# Our own levels (NOT the official UK index, so none of the DAQI colours)
LEVEL_ORDER = ["Normal", "Elevated", "Serious"]
LEVEL_COLOURS = {
    "Normal": "#5B6770",
    "Elevated": "#B7791F",
    "Serious": "#9B2C2C",
}

# Plain words shown beside each level, the same wording as the alert email
LEVEL_PHRASES = {
    "Normal": "typical for London",
    "Elevated": "slightly higher than usual for London",
    "Serious": "higher than usual for London",
}

POLLUTANT_NAMES = {
    "NO2": "Nitrogen dioxide (NO₂)",
    "PM2.5": "Fine particles (PM2.5)",
    "PM10": "Dust particles (PM10)",
    "O3": "Ozone (O₃)",
}