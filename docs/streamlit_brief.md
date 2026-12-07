# Streamlit brief for Ade: add the forecast (due Tue 8 Dec, freeze Wed 9 Dec)

Paste this whole file into your AI assistant together with `streamlit/app.py`, `loaders.py`,
`config.py` and one existing component, then work through the tasks in order.

## Why

The page on `main` shows **yesterday** only. Our pitch is "we spot unusually polluted days for
London before they happen, and explain why", so the forecast has to be the first thing on the
page. In the demo the page sits next to the Copilot Studio agent: the page is the evidence, the
agent is the thinking. They must never disagree.

## Rules (these matter more than looks)

1. **Read-only.** The page downloads files and draws them. It never fetches air data, never
   predicts, never calls the agents.
2. **Never work out a level.** Print `likely_level` exactly as it is in the forecast file. Do not
   recompute it from the percentile. Same for every other figure: no rounding beyond display.
3. **Today and tomorrow come from `target_date`, not `lead_days`.** Compare `target_date` with
   the real date (Europe/London). If the file was made yesterday, lead 2 is today and there is
   no tomorrow: show "No forecast yet" for tomorrow, do not relabel.
4. **Stale banner.** If `made_on` is not today's date, show a yellow banner: "This forecast was
   made on <made_on>. Today's has not been published yet."
5. **Wording.** Serious / Elevated / Normal are our own levels: how unusual a day is for London
   against the past year. They are **not** the official index (DAQI). Never write poor, bad,
   unhealthy, unsafe or dangerous. Use "higher than usual". Say "is forecast to be", never
   "will be". Always show the typical error next to a forecast figure.
6. **Do not use the DAQI colours for our levels** (people would read them as the official
   index). Keep DAQI colours only on the official index badge. Levels: Normal grey `#5B6770`,
   Elevated amber `#B7791F`, Serious dark red `#9B2C2C`, each with the word, not colour alone.
7. Keep the existing structure: one file per section in `streamlit/components/`, loading in
   `loaders.py` with `@st.cache_data(ttl=3600)`, addresses in `config.py`. Loaders return `None`
   on failure and the section shows a short message instead of crashing the page.
8. Do not change anything outside `streamlit/`, `.streamlit/` and `requirements.txt`.

## Files to read (all in `data/latest/` on `main`, same base address as now)

| File | Columns | Use |
| --- | --- | --- |
| `forecast.csv` | city, made_on, based_on_date, target_date, lead_days, pollutant, predicted_ugm3, typical_error_ugm3, persistence_error_ugm3, predicted_percentile, likely_level, forecast_wind_kmh, forecast_rain_mm, forecast_temp_c, forecast_mixing_height_m, note | Forecast cards and chart. 8 rows: 4 pollutants x 2 days |
| `daily.csv` | pollutant, date, avg_ugm3, sites_reporting, wind_avg_kmh, rain_total_mm, temp_avg_c, mixing_height_m | Last 14 measured days for the chart (365 days are in the file) |
| `backtest.csv` | pollutant, lead_days, days_tested, model_error_ugm3, persistence_error_ugm3, level_correct_pct, serious_days, serious_caught, false_serious | "How good is the forecast?" |
| `summary.csv`, `summary_report.txt` | as now | Existing sections |

`persistence` means the simple guess "same as the last measured day". Plain meanings of every
column: `data/sample/README.md` and `docs/forecast_explained.md`.

## Tasks, in order

1. **Loaders**: `load_forecast()`, `load_daily()`, `load_backtest()`. Add a fallback: if GitHub
   cannot be reached, read the same file from the local `data/latest/` folder, so the demo still
   works offline.
2. **`components/forecast_cards.py`**: two cards, Today and Tomorrow, each with the date. A
   day's level is the worst `likely_level` of its four rows. Under the level: the deciding
   pollutant (highest `predicted_percentile`), e.g. "Fine particles (PM2.5): 19.9 µg/m³, give or
   take 5.5. Higher than on 95 in every 100 days this year." Show any `note` in small text.
   One caption under both cards: "Levels compare a day with London's past year. They are not the
   official UK air quality index."
3. **`components/forecast_chart.py`**: pollutant picker, then a line of the last 14 measured
   days from `daily.csv`, continued by the forecast days as a dashed line, with a shaded band of
   plus and minus `typical_error_ugm3`.
4. **`components/forecast_accuracy.py`**: grouped bars from `backtest.csv`, our model against
   the simple guess, per pollutant, with a 1 day / 2 days ahead switch. Under it, one honest
   line per pollutant: "Caught <serious_caught> of <serious_days> Serious days, <false_serious>
   false alarms, over <days_tested> days." Show the weak results too; we are marked on honesty.
5. **Page order in `app.py`**: stale banner, forecast cards, forecast chart, Ask the agent,
   "Yesterday, measured" (the existing headline, weather strip and data issues), then an
   expander "Evidence" holding accuracy, weather links, peak hours and the source tables.
6. **Small fixes**: the footer says data refreshes at 06:00 UTC; it now runs at 06:00 and 12:00
   UTC and can be late, so print the real `made_on` instead. Update `streamlit/README.md`
   (history file is published now; add the new sections to "What is built").
7. **Deploy** on Streamlit Community Cloud from `main`, main file `streamlit/app.py`, so the
   demo does not depend on a laptop. Send Lanre the link. Lanre sends you the agent link for
   `AGENT_URL`.

## Checks before you open the PR (write down what you expect first, then look)

| Check | Expected |
| --- | --- |
| Open the page, compare the cards with `forecast.csv` on GitHub | Level, figure, error and percentile match the file exactly |
| Ask Lanre for the Coordinator's answer for the same day | Same levels and same deciding figures as the cards |
| Point the loaders at `data/sample/test_serious/` | Today and tomorrow both show Serious, no crash |
| Temporarily break the forecast address | Forecast sections show a short message; "Yesterday" sections still load |
| Edit a local copy so `made_on` is yesterday | Stale banner appears; lead 2 is shown as Today; Tomorrow says "No forecast yet" |
| Search the page text for poor, bad, unhealthy, unsafe, dangerous, "will be" | None found |
| Narrow the browser to phone width | Cards stack, nothing overlaps |

Branch `ade/forecast` from the latest `main`, one PR, screenshots of the checks in the PR text.
