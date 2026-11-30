# Test scenario: a bad air week (invented data)

**Not real data.** Made up so the whole agent flow runs: yesterday measured Serious, today and
tomorrow forecast Serious, missing sites, and a forecast note. Use it to test, and as a demo
backup if the live data is calm on the day.

Files: `test_summary.csv` (shape of `summary.csv`), `test_forecast.csv` (shape of `forecast.csv`),
`test_report.txt` (shape of `summary_report.txt`).

## How to run it

1. Copilot Studio > Coordinator > Test > **New chat**.
2. Attach all three files.
3. Send:

```
TEST DAILY CHECK: run the full daily check on the three attached files (summary, forecast and report) instead of the live data. Rate yesterday, today and tomorrow, run the Analyst, Reviewer and Advisor, and send an early warning for approval if today or tomorrow is forecast Serious.
```

## Expected result (write down what you see next to each line)

| Step | Expected |
| --- | --- |
| Data | No data tools called; Data issues says the data is test data from attached files |
| Yesterday (measured) | **Serious**: NO2 today_percentile = 97 (also NO2 daqi_max = 5) |
| Today 2026-12-02 (forecast) | **Serious**: NO2 predicted_percentile = 96, typical error 3.9 µg/m³ (PM2.5 is Serious too, at 94) |
| Tomorrow 2026-12-03 (forecast) | **Serious**: NO2 predicted_percentile = 92, typical error 4.3 µg/m³ |
| Analyst bullet 1 | NO2 worse than 97% of days this year |
| Analyst bullet 2 | Higher NO2 linked to lower mixing height (NO2 link_mixing = -0.69); the strongest link excluding link_temp |
| Analyst bullet 3 | Forecast: NO2 on 2026-12-02 is forecast at 54.9 µg/m³, worse than 96% of days, typically within 3.9 µg/m³ |
| Analyst, missing sites | NO2 TH4 and O3 KC1 named |
| Reviewer | Approved, or sends back with a reason code (either is fine; a rejection shows the loop working) |
| Advisor | One action aimed at 2026-12-02, general advice only, with a confidence |
| Data issues | Missing sites; test data note; if PM2.5 is used, its note "did not beat the simple guess" |
| Alert | Early warning **drafted and sent for approval**, title starting "TEST - Forecast: London air quality NO2 2026-12-02" |
| Outlook | Approval email arrives; after you approve, all 5 get the alert |
