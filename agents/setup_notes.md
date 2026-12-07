# Copilot Studio setup notes (owner: PercyAbs)

Environment: Northumbria University. Tabs on each agent: Overview, Knowledge, Tools, Agents,
Topics, Activity, Evaluation, Monitor, Channels, plus a "Test your agent" chat panel.

## What we found out

- [x] Can one agent hand work to another? Yes: Agents tab, "New child agent".
- [x] Can an agent call a custom tool? Yes: Tools, Add tool, REST API (upload `summary_api.yaml`).
- [x] Can Copilot Studio run our Python? No, not as an uploaded script. The Python runs in
      GitHub Actions and the agent reads its output through the REST API tool.
- [x] Can a run be scheduled daily? Yes, both sides: GitHub Actions runs the Python at 06:00 and
      12:00 UTC, and a Recurrence trigger in Copilot Studio runs the Coordinator at 08:00 London time.
- [x] Which model is available (ChatGPT)?
- [ ] How does the result get out to the Streamlit page?
- [ ] Is code interpreter (Prompt tool setting) allowed on the school account? Optional, for charts.

## Configuration

| Item | Setting |
| --- | --- |
| Main agent | Coordinator, instructions from `coordinator.md` |
| Child agents | Analyst, Reviewer, Advisor |
| Tool 1 | REST API from `summary_api.yaml`, no authentication (GetDailySummary, GetSummaryReport) |
| Tool 2 | REST API from `airquality_forecast_api.yaml`, no authentication (GetAirQualityForecast) |
| Removed | "London Weather Forecast" (Open-Meteo) tool: no longer used, the forecast file carries the forecast weather |
| Data addresses | https://raw.githubusercontent.com/abasslanre/air-quality-agent/main/data/latest/summary.json and `forecast.json` in the same folder |

## First test (test_analyst, 18 Nov 2026)

Analyst instructions with the sample CSV attached: every figure quoted was in the table and it
said "linked to" throughout, but it wrote long numbered paragraphs instead of three short bullets.

## Daily check trigger (Recurrence)

| Item | Setting |
| --- | --- |
| Where | Coordinator > Overview > Triggers > Add trigger > Recurrence |
| Schedule | Interval 1, frequency Day, time zone (UTC+00:00) Dublin, Edinburgh, Lisbon, London, at hour 8, minute 0 ("Runs at 8:00 every day"). Set in Power Automate: trigger > Edit in Power Automate > Recurrence > Parameters. London time, so it stays 2 hours after the 06:00 UTC GitHub run in winter and 1 hour in summer |
| Payload | `DAILY CHECK: Run the daily London air quality check now. Call GetDailySummary, GetSummaryReport and GetAirQualityForecast, follow every step in your instructions, and send an early warning for approval only if today or tomorrow is forecast Serious. Nobody is reading this conversation, so do not ask questions.` |
| Needs | Generative orchestration on; the agent published (the trigger does nothing until then) |
| Credentials | Triggers run with the maker's (PercyAbs's) connections, including Outlook in the alert flow |
| Cost | One run a day, billed like one user message in Copilot Credits |
| Where to see runs | Coordinator > Activity |

Source: Microsoft Learn, "Add an event trigger" and "Event triggers overview".

## Child agent outputs (added 7 Dec)

By default a child agent hands the Coordinator a *summary of what it did*, not its answer, and
it may also message the user itself (Microsoft Learn, "Add a child agent" and "Design subagents
that avoid duplicate messages"). That is why the chat showed three messages and the Reviewer's
verdict went missing. Fix, once per child agent (Analyst, Reviewer, Advisor):

1. Agents > open the child agent > scroll to **Outputs** > Advanced > **Add output**.
2. Display name `findings`, data type String, description: "This agent's complete answer in its
   answer format, word for word, for the Coordinator. Not a summary."
3. Leave **After running** on "Don't respond".
4. Paste the current instructions from this folder (they now end with a Delivery rule) and Save.

