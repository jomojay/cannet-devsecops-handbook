# Threat model: <application or feature>

Handbook chapter 04. Store next to the code; update in the same pull request as any change that adds a
data flow or crosses a trust boundary.

## 1. What are we building?
- Purpose, users, data classification, tier.
- Data flow diagram (link to Threat Dragon JSON or an image), with trust boundaries marked.

## 2. What can go wrong? (STRIDE per element and per boundary crossing)

| ID | Element or flow | STRIDE | Threat | Likelihood (1-3) | Impact (1-3) | Risk |
| --- | --- | --- | --- | --- | --- | --- |

## 3. What are we going to do about it?

| ID | Decision (mitigate / transfer / avoid / accept) | Mitigation | Requirement ID | Ticket |
| --- | --- | --- | --- | --- |

## 4. Did we do a good job?
- Reviewed by AppSec on: ____ . Every High threat has a ticket: yes / no.
- Detection rules created for: ____ .
