# Send Air Quality Alert: the human in the middle (agent flow, owner: Lanre)

## In plain English

1. The 08:00 **DAILY CHECK** finds today or tomorrow forecast Serious and drafts an early warning.
2. It calls this flow. The flow tells the agent "sent to a person for approval" straight away, so
   the agent does not sit waiting.
3. **Lanre gets an Outlook email** with the draft and three boxes: Approve (Yes/No), an optional
   edited version of the message, and an optional note.
4. He reads it and decides:
   - **Yes, box empty** -> the draft goes out as written.
   - **Yes, edited text in the box** -> his edited version goes out instead.
   - **No** -> nothing is sent.
   - **No answer by 18:00** -> the request expires and nothing is sent (a stale warning is worse
     than none).
5. If approved, **all 5 team members** get the alert email. Our university emails stand in for the
   real audience (council officers, schools); nobody outside the university is ever emailed.

Only the DAILY CHECK calls this flow, never a chat, so Lanre gets at most one request a day.

Decided 29 Nov 2026: approver Lanre only; recipients the 5 team members; approver can edit.
Based on Microsoft Learn, "Request information from human review in agent flows". Microsoft's
rules: requests go by Outlook only, only to people inside our tenant, and if several people are
assigned the first answer counts.

## Build it (Copilot Studio > Flows > New agent flow)

Screen names may differ slightly. Avoid spaces in input names (Microsoft's known issue: names with
spaces can come back wrapped in `{{ }}`).

| # | Step | Settings |
| --- | --- | --- |
| 1 | Trigger: **When an agent calls the flow** | Three Text inputs, each with a description so the agent fills the right one: `AlertTitle` ("Email subject. One short line under 100 characters, e.g. 'Air quality notice: higher than usual pollution forecast for London on 2 December'. No figures."), `AlertMessage` ("Email body for the public, in the layout from the Coordinator's instructions, each part on its own line."), `Seriousness` ("Always the word Serious.") |
| 2 | **Respond to the agent** | Output `Status` (Text) = `Sent to a person for approval` |
| 3 | **Request for information** (Human review) | Title: `APPROVAL NEEDED: ` + `AlertTitle`. Message: `AlertMessage`, then a blank line, then `Approve to email the team. Leave EditedMessage empty to send the draft as it is.` Assigned to: Lanre's university email. Inputs: `Approve` (Yes/No, required), `EditedMessage` (Text, optional, placeholder "Only fill this to change the wording"), `ReviewerNote` (Text, optional). **Settings tab > Timeout: `PT10H`** (10 hours: a request sent at 08:00 expires at 18:00) |
| 4 | **Condition**: left side (fx) `or(equals(toLower(string(outputs('Request_information')?['body/boolean'])), 'true'), equals(toLower(string(outputs('Request_information')?['body/boolean'])), 'yes'))`, is equal to, right side (fx) `true` | **Gotcha (found 29 Nov):** the action does not use our input names inside. Approve comes back as `body/boolean`, EditedMessage as `body/text`, ReviewerNote as `body/text_1` (see the run's Outputs). Referencing `body/Approve` returns nothing, so the condition is always False and no email is sent |
| 5 | If yes: **Condition**: left side (fx) `empty(outputs('Request_information')?['body/text'])`, is equal to, right side (fx) `true` | Checks whether he changed the text (True = not edited) |
| 6a | If empty: **Send an email (V2)** (Office 365 Outlook) | To: the 5 team emails separated by `;`. Subject: `AlertTitle`. Body: an fx expression that turns line breaks into email line breaks, `replace(<AlertMessage>, decodeUriComponent('%0A'), '<br>')` (insert `<AlertMessage>` from Dynamic content inside the fx box), then the footer (below) on new lines |
| 6b | If not empty: **Send an email (V2)** | Same, but `replace(<EditedMessage>, decodeUriComponent('%0A'), '<br>')` |
| 7 | If no (step 4): nothing | Nothing is sent |

Footer for both emails:

```
Approved by a person before sending. This is a forecast, not a measurement, and may be wrong.
London Air Quality agent - LD7237 student project, Northumbria University London.
```

Then: **Save**, **Publish** the flow, and in the Coordinator > Tools make sure "Send Air Quality
Alert" points at this flow with the three inputs.

Team emails for step 6 (fill in):

| Name | University email |
| --- | --- |
| Lanre | |
| Carlos | |
| Daniel | |
| Precious | |
| Ade | |

## Rules

- Recipients are team members only, inside the university tenant. Never real external contacts.
- The approval request comes through Outlook only.
- The flow runs with Lanre's Outlook connection (triggers use the maker's credentials).
- Agent flow runs use Copilot Credits; one a day at most.
- A timed-out request shows as a failed run in the flow's run history. That is expected: nothing
  was sent.

## Tests

| Test | Expected |
| --- | --- |
| Flow designer > Test, with a sample title and message; approve, EditedMessage empty | Approval email to Lanre; after Submit, all 5 get the alert with the draft text and footer |
| Same, approve with text in EditedMessage | All 5 get the edited text, not the draft |
| Same, reject | Approval email arrives; nobody gets an alert |
| Same, do not answer (set the timeout to `PT5M` for this test only, then back to `PT10H`) | After 5 minutes the run stops; nobody gets an alert |
| Chat question on a day forecast Serious | Agent does not call the flow; Alert line says early warnings are sent by the daily check |
| New test chat, attach `data/sample/sample_forecast.csv`, type a message starting "DAILY CHECK" | Agent calls the flow once (tomorrow's NO2 is Serious in the sample) and replies "Sent to a person for approval"; approval email arrives |
| Forecast with today and tomorrow both Elevated or Normal (even if yesterday was Serious) | Agent does not call the flow; "Alert: not needed" |
| Forecast tool fails | No alert; "Forecast unavailable" under Data issues |

## What the public alert looks like (example, test data)

Subject: `TEST - Air quality notice: higher than usual pollution forecast for London on 2 December`

```
Air pollution in London is forecast to be higher than usual on 2 December.

Nitrogen dioxide, a polluting gas, is expected to be higher than on 96 in every 100 days this year.
3 December is also forecast to be higher than usual.
How this compares: this is about an unusual day for London, not the official UK air quality index. The official index for 1 December was 3 out of 10 (Low).

What you can do: Most people can carry on as usual on 2 December; if you have asthma or a heart or lung condition, consider taking physically demanding outdoor activity more gently and follow your doctor or nurse's usual advice.

How sure we are: Likely

Details for staff: NO2 forecast 54.9 µg/m³, usually accurate to within 3.9 µg/m³. Based on data up to 2026-12-01.

Approved by a person before sending. This is a forecast, not a measurement, and may be wrong.
London Air Quality agent - LD7237 student project, Northumbria University London.
```

Why line breaks needed a fix: Outlook emails are HTML, which ignores plain line breaks, so the
whole message arrived on one line. The `replace(..., decodeUriComponent('%0A'), '<br>')`
expression swaps each line break for an HTML one.
