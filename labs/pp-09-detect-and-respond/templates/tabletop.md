# Tabletop: <scenario name>

Handbook PP-09 step 5. A paper exercise: no systems touched. 60 to 90 minutes with the people who would really respond.

## Scenario
Two or three sentences. For the lab: a credential-stuffing wave against CanNet Mobile that views 41 customers'
balances (names and balances, no money moved), and reaches CanNet Payments Inc. in the US.

## Timeline (fill in real times; use tools/regulator_clock.py for the deadlines)

| Time (UTC) | What we know | Action | Who |
| --- | --- | --- | --- |
| T0 | Alert: customer-credential-stuffing fires | SOC triages | SOC |
| T0 + 15m | Confirmed: 41 accounts viewed, no transfers | Raise to Sev 1, open bridge | SOC lead |
| ... | | | |

## Regulator clocks (from the calculator)
Paste the output of `python tools/regulator_clock.py --aware <T0> --classified <classification time>`.

| Deadline | Owner | Due | Met? |
| --- | --- | --- | --- |

## Draft DORA initial notification
Four short paragraphs, enough to file inside 4 hours even while the investigation continues:
- What happened and when the bank became aware.
- Systems and customers affected (best current estimate).
- Immediate actions taken.
- Next update time.

## What we learned
- One thing that worked, one that did not, and one change to make (a new detection, a faster path to the bridge,
  a missing contact).
