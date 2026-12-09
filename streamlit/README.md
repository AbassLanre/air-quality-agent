# streamlit/ (Ade)

The page shows the **data**; the Copilot Studio agent shows the **thinking**. Streamlit is the
evidence wall: what happened, what is forecast, and how far to trust the forecast. The agents read
the same numbers and decide what they mean and what to do. In the demo the two sit side by side,
so markers can see the agent's claims match real data.

| | Copilot Studio agent | Streamlit page |
| --- | --- | --- |
| Shows | Decisions, review loop, action, early warning | Charts, the forecast, yesterday's measured figures, and how accurate the forecast has been |
| Answers | "What does it mean and what should we do?" | "What happened, and what is forecast?" |
| Updates | When someone asks the agent | Whenever the data files are refreshed (06:00 and 12:00 UTC, and it can be late) |

The page is **read-only**. It never fetches air data, predicts anything, calculates a new level,
or calls the agents. It downloads the same files the agents read and draws them.

---

## Run the page

You need Python 3.11 or newer and Git. These steps are for Windows using Git Bash (the terminal
inside VS Code works too). Run every command from the **repo root** (the `air-quality-agent`
folder), not from inside `streamlit/`. The root matters because the page theme in
`.streamlit/config.toml` is read from where you start Streamlit.

**1. Create the virtual environment (first time only).**

```
python -m venv ~/aqenv
```

The environment is deliberately made in a short location (`C:\Users\<you>\aqenv`). If the repo
sits in a folder with a long name, installing Streamlit inside the repo fails with a Windows
"path not found" error, because some of its files have very long paths.

**2. Switch it on (every time you open a new terminal).**

```
source ~/aqenv/Scripts/activate
```

You should see `(aqenv)` at the start of the line. Use forward slashes in Git Bash.
(In Command Prompt it is `%USERPROFILE%\aqenv\Scripts\activate`. On Mac or Linux it is
`source ~/aqenv/bin/activate`.)

**3. Install the libraries (first time only).**

```
pip install streamlit pandas plotly requests tzdata
```

**4. Start the page.**

```
streamlit run streamlit/app.py
```

A browser tab opens at http://localhost:8501. If Streamlit asks for an email, press Enter to skip.
Leave the terminal running. The page refreshes when you save a file. To stop it, click in the
terminal and press **Ctrl+C**.

### If something goes wrong

| Problem | Cause and fix |
| --- | --- |
| `streamlit: command not found` | The environment is not switched on. Check for `(aqenv)` and repeat step 2. |
| `ModuleNotFoundError: No module named 'config'` or `'components'` | You started Streamlit from the wrong folder, or a file is misplaced. Run from the repo root. |
| `NameError: name '...' is not defined` | A function is called in `app.py` but its import line is missing. Add the import. |
| The theme looks plain | `.streamlit/config.toml` is not in the repo root, or Streamlit was not restarted. |
| The page shows old data | Click **Refresh data** at the top of the page (downloads the files again), or restart Streamlit. |

---

## What the page shows

Top to bottom, in this order:

1. **Stale banner.** A yellow banner if the forecast file was not made today.
2. **Forecast cards.** Today and Tomorrow, each with its date, the day's level, and the deciding
   pollutant with its typical error and percentile.
3. **Measured and forecast.** A pollutant picker, then the last 14 measured days, continued by the
   forecast days as a dashed line with a shaded band of the typical error.
4. **Ask the agent.** A link to the published Copilot Studio agent.
5. **Yesterday, measured.** Headline cards (average, percentile, official index), yesterday's
   weather, and data issues (missing monitoring sites).
6. **Evidence** (collapsed). "How good is the forecast?", the weather link chart, typical peak
   hours, and the source tables (`summary.csv`, `forecast.csv`, `backtest.csv`).

### Wording rules (these matter more than looks)

- **Our levels are not the official index.** Normal, Elevated and Serious are our own levels: how
  unusual a day is for London against the past year. The official UK index (DAQI) appears only on
  its own badge in "Yesterday, measured".
- **Print the level exactly as the file has it.** The page never works out a level from a
  percentile, and never rounds beyond display.
- **Today and Tomorrow come from `target_date`**, compared with the real date in London. If the
  file was made yesterday, lead 2 is Today and Tomorrow says "No forecast yet". Days are never
  relabelled.
- **Say "is forecast to be", never "will be".** Always show the typical error next to a forecast
  figure.
- **Do not use the words** poor, bad, unhealthy, unsafe or dangerous. Use "higher than usual".
- **Level colours** are Normal grey, Elevated amber and Serious dark red, always with the word on
  them. They are deliberately not the DAQI colours.
- **Weather links** are worded "linked to", never "caused by".

---

## Data the page reads

The page reads the same files the agents read, straight from GitHub, so both show the same day.
GitHub Actions refreshes them at 06:00 and 12:00 UTC. No key is needed. All files are in
`data/latest/`.

| File | Address | Used for |
| --- | --- | --- |
| Summary | `https://raw.githubusercontent.com/abasslanre/air-quality-agent/main/data/latest/summary.csv` | Yesterday, one row per pollutant |
| Report | `https://raw.githubusercontent.com/abasslanre/air-quality-agent/main/data/latest/summary_report.txt` | When the report was made, and which sites are missing |
| History | `https://raw.githubusercontent.com/abasslanre/air-quality-agent/main/data/latest/daily.csv` | Last 14 measured days on the forecast chart |
| Forecast | `https://raw.githubusercontent.com/abasslanre/air-quality-agent/main/data/latest/forecast.csv` | Today and Tomorrow cards, forecast chart (8 rows: 4 pollutants x 2 days) |
| Backtest | `https://raw.githubusercontent.com/abasslanre/air-quality-agent/main/data/latest/backtest.csv` | "How good is the forecast?" |

Column meanings are at the top of `data/summarise.py`, in `data/sample/README.md` and in
`docs/forecast_explained.md`.

- **Caching.** Downloads are remembered for one hour (`@st.cache_data(ttl=3600)`).
- **Offline fallback.** If GitHub cannot be reached, the loaders read the same file from
  `data/latest/` in the project, so the demo still works offline.
- **Failures are isolated.** If a file cannot be loaded at all, only the sections that need it show
  a short message. The rest of the page still loads.

---

## What is built

Last updated: 8 Dec 2026.

| Item | Status |
| --- | --- |
| Stale-forecast banner (shown if the forecast was not made today) | Done |
| Forecast cards: Today and Tomorrow chosen by `target_date`, level and deciding pollutant as written in the file | Done |
| Forecast chart: last 14 measured days, dashed forecast, shaded typical error | Done |
| "How good is the forecast?" from the backtest, with honest counts (inside Evidence) | Done |
| Yesterday, measured: headline cards, official index badge, weather tiles, data issues | Done |
| Evidence expander: accuracy, weather links, peak hours, source tables | Done |
| Sections fail independently, with friendly messages | Done |
| Offline fallback to `data/latest/` | Done |
| Mobile layout (cards stack, charts fit the screen) | Done, checked at phone width |
| "Ask the agent" button | Built, waiting for the published agent link |
| Hosting on Streamlit Community Cloud | Not started |
| Saved-results tab (demo backup from `data/results/`) | Not started |
| Longer trend charts (30 to 90 days) and scatter charts against weather | Not built (`daily.csv` is now published, so they are possible) |

Every figure on the page matches the data files. The "Source data" tabs in the Evidence expander
show the exact rows for checking.

---

## How the code is organised

Each section of the page is its own small file, so one can be changed, added or removed without
touching the others.

```
streamlit/
├── app.py                    Builds the page. Loads the data, then calls each section in order.
├── config.py                 Web addresses, colours, level order and the agent link.
├── loaders.py                Downloads and reads the files, with the offline fallback.
├── helpers.py                Shared helpers (today's date in London).
└── components/
    ├── __init__.py           Empty file that marks this folder as a package.
    ├── stale_banner.py       Yellow banner if the forecast is not from today.
    ├── forecast_cards.py     Today and Tomorrow forecast cards.
    ├── forecast_chart.py     Measured days, forecast and typical error band.
    ├── forecast_accuracy.py  Backtest bars and honest counts.
    ├── ask_agent.py          "Ask the agent" box.
    ├── badge.py              Official-index badge (DAQI colours) and level badge (our colours).
    ├── headline.py           The four pollutant cards for yesterday.
    ├── weather_strip.py      Yesterday's weather tiles.
    ├── weather_links.py      Weather link bar chart.
    ├── daily_pattern.py      Usual peak against yesterday's peak chart.
    └── data_issues.py        Missing-site warnings.
.streamlit/
└── config.toml               Page theme (in the repo root, outside this folder).
```

### Add a new section

1. Create `components/my_section.py` with a function such as `show_my_section(data)`.
2. In `app.py`, import it and add one call where you want it on the page.

### Change a setting (all in `config.py`)

- **Agent links:** not in `config.py`, because the repo is public. They are read from Streamlit
  secrets: locally, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` (git-ignored)
  and paste the links; on Streamlit Community Cloud, paste the same lines into the app's
  **Settings > Secrets**. `AGENT_URL` is the published chat link. `AGENT_STUDIO_URL` (the
  Coordinator's Overview page, with the "Test your agent" chat) and `AGENT_ACTIVITY_URL` (its
  Activity page, every run including the 08:00 daily check) only work for team members signed in
  with their university account. A button is hidden while its link is empty.
- **Level colours:** `LEVEL_COLOURS` (Normal, Elevated, Serious). Keep them away from the DAQI
  colours.
- **Pollutant colours and names:** `POLLUTANT_COLOURS` and `POLLUTANT_NAMES`. They apply to every
  chart and card.
- **Official index colours:** `DAQI_COLOURS`.
- **Data addresses:** `BASE_URL`.
- **Timezone for "today":** `TIMEZONE` (Europe/London).

---

## Testing

Write down what you expect before you look.

| Check | How | Expected |
| --- | --- | --- |
| Figures match | Compare the cards with `forecast.csv` on GitHub | Level, figure, error and percentile match exactly |
| Matches the agent | Ask Lanre for the Coordinator's answer for the same day | Same levels and deciding figures as the cards |
| Serious day | Point the loaders at `data/sample/test_serious/` (temporary edit of `LOCAL_DIR` and `BASE_URL`; undo afterwards) | Today and Tomorrow both Serious, no crash |
| Forecast fails alone | Temporarily break `FORECAST_URL` and move the local `data/latest/forecast.csv` aside | Forecast sections show a short message; "Yesterday, measured" still loads |
| Stale file | Use a forecast whose `made_on` is not today | Banner shows; lead 2 is Today; Tomorrow says "No forecast yet" |
| Wording | Search the page and `streamlit/*.py` for poor, bad, unhealthy, unsafe, dangerous, "will be" | None in page text |
| Phone width | Browser dev tools (F12, then Ctrl+Shift+M) | Cards stack, nothing overlaps |

Undo every temporary edit before committing (`git diff` should show only intended changes).

---

## Hosting

Free on Streamlit Community Cloud, connected to the public repo, branch `main`, main file
`streamlit/app.py`. It reads the root `requirements.txt`, which must list `streamlit`, `pandas`,
`plotly`, `requests` and `tzdata`. The page then follows the data files with no one touching it.
Send the link to Lanre.

---

## Demo flow

1. Streamlit: yesterday's levels and the forecast cards ("tomorrow NO2 forecast Serious").
2. Copilot: "Is tomorrow going to be bad?" It rates yesterday, today and tomorrow, gets its
   explanation checked, and gives an action for the bad day.
3. Tomorrow is forecast Serious, so the early-warning draft arrives by Outlook for approval;
   approve it live.
4. Back to Streamlit: the figures the agent quoted are on the page, and the accuracy section shows
   how far to trust the forecast.

---

## Done when

Someone who has never seen the project can open the page and understand yesterday's air quality
and the forecast without help, and every figure on it matches `data/latest/summary.csv` and
`data/latest/forecast.csv`.

## Working rules

- Work on your own branch. Only change files in `streamlit/`, `.streamlit/` and the root
  `requirements.txt`.
- Do not rename the columns of the sample files or the fields of `data/sample/sample_result.json`.
- Never commit keys or passwords (put them in `.env`, which is already ignored).
- Any decision goes in `docs/decision_log.md` with the date and the reason.