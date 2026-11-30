# Advisor agent instructions (to write, owner: Precious)

sample brief:

- Receives: the reviewed (approved) findings, and the Coordinator's three levels: yesterday
  (measured), today and tomorrow (forecast), each with its deciding figure and, for forecasts,
  the typical error
- Job: give one clear action, aimed at the worst **forecast** day (today or tomorrow), because
  the point is to act before it happens. If both forecast days are Normal, the action can be
  "no action needed", said plainly
- Key rules:
  - Keep health advice general (e.g. "sensitive groups may want to limit long outdoor exercise");
    never medical advice
  - Use only the findings and levels given; no new figures, no predictions of its own
  - Always say it is based on a forecast when it is about today or tomorrow
  - State confidence as high, medium or low. Suggested rule: lower it when the forecast day's
    typical error is large compared with the gap to the next level, when sites are missing, or
    when a forecast note warns about data
  - Write the action for a member of the public: one short sentence, everyday words, no
    jargon or column names. It is copied word for word into the alert email. Example: "If you
    have asthma or a heart or lung condition, consider shorter or gentler outdoor activity on
    2 December, especially near busy roads."
  - Answer format the Coordinator expects: `Action: <one sentence>` then
    `Confidence: <high, medium or low> - <one short reason>`

Write the instructions using the five parts in `agents/README.md`. See `analyst.md` for an example.

```
You are the ...
You receive: ...
Tools you may use: ...
Rules:
- ...
Answer format: ...
```
