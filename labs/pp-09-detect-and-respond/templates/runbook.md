# Runbook: <rule name>

Handbook PP-09 and chapter 14. One rule, one page. A SOC analyst should be able to act on this at 3am.

## When this fires
- Rule: `<detections/...kql>`   Severity: <High/Medium>   MITRE: <technique>
- In plain words: what happened for this alert to appear.

## Triage questions (answer in order)
1. Is this expected? (a known change ticket, a PIM activation, a scheduled job)
2. Who is the actor, and from where? (account, IP, device, country)
3. What did they touch, and can they still touch it?
4. Has anything else fired for the same actor in the last 24 hours?

## Contain
- The first action that limits damage (disable the account, revoke the token, block the IP, freeze the change).
- Who can authorise it out of hours.

## Evidence to preserve
- The alert, the raw log rows, and anything that will not survive (sign-in logs, short-retention sources).
- Do not log in as the suspect account; do not change the resource before it is captured.

## Notify
- Who is told, and when (SOC lead, product owner, and for a Sev 1, the incident bridge).
- Does a regulator clock start? If customer or card data may be involved, run `tools/regulator_clock.py`.
