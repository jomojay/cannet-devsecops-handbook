# Threat model: CardHub card controls (freeze, unfreeze, view card)

Handbook PP-01. Reference answer: compare with yours only after you have written your own.

## 1. What are we building?

- **Purpose:** customers view their cards and freeze or unfreeze them from the CanNet Mobile app.
- **Users:** retail customers (internet), CanNet support staff (internal), the card processor (third party).
- **Data:** card number (PAN, PCI DSS), card status, customer ID. **Tier:** 0 (card platform).
- **Trust boundaries:**
  - **B1 Internet to CanNet:** the app and the network are controlled by the customer or an attacker; Front Door is the first thing CanNet controls.
  - **B2 Edge to PCI spoke:** only API Management may reach CardHub, through the hub firewall.
  - **B3 CardHub to data and keys:** the database and Managed HSM accept only CardHub's managed identity over private endpoints.
  - **B4 CanNet to the card processor:** a third party; we trust its certificate, not its network.

```mermaid
flowchart LR
  app[CanNet Mobile app] -->|HTTPS, OAuth token| fd[Front Door + WAF]
  fd --> apim[API Management]
  apim --> api[CardHub API on AKS]
  api --> db[(Card database)]
  api --> proc[Card processor]
  api --> kv[Key Vault / Managed HSM]
  api --> logs[Sentinel]
```

## 2. What can go wrong?

| ID | Element or flow | STRIDE | Threat | Likelihood (1-3) | Impact (1-3) | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| T01 | App to API: GET /cards/{id} | I | A logged-in customer changes the card ID in the request and reads another customer's card (BOLA) | 3 | 3 | 9 |
| T02 | CardHub API to card processor | S | An attacker who learns the processor API key calls the processor as CanNet and freezes or unfreezes any card | 2 | 3 | 6 |
| T03 | App to API: login token | S | A stolen or replayed access token lets an attacker act as the customer | 2 | 3 | 6 |
| T04 | App to API: POST /cards/{id}/freeze | T | The customer's card ID is swapped in transit or in the app to unfreeze someone else's card | 2 | 3 | 6 |
| T05 | CardHub API to card database | T | A SQL injection in the card search changes card status or limits | 1 | 3 | 3 |
| T06 | CardHub API | R | A customer says "I never unfroze my card" before a fraud loss and CanNet cannot prove who did it | 2 | 2 | 4 |
| T07 | Support staff using the admin endpoint | R | A support agent unfreezes a card for an accomplice and no record ties the action to the agent | 2 | 3 | 6 |
| T08 | API responses and logs | I | Full card numbers appear in responses, error messages or logs | 2 | 3 | 6 |
| T09 | Card database backups | I | A backup copied to a public storage account exposes every card | 1 | 3 | 3 |
| T10 | Front Door to CardHub | D | A bot floods /freeze so legitimate customers cannot freeze a stolen card | 2 | 2 | 4 |
| T11 | CardHub to card processor | D | The processor is slow and CardHub threads hang, taking the whole card service down | 2 | 2 | 4 |
| T12 | Support admin endpoint | E | A customer token is accepted by the admin endpoint because only the path, not the role, is checked | 2 | 3 | 6 |
| T13 | CardHub pod on AKS | E | A compromised dependency runs as root in the pod and reads the managed identity token for Key Vault | 1 | 3 | 3 |
| T14 | Build pipeline to AKS | T | An unsigned image pushed by a stolen token replaces CardHub in production | 1 | 3 | 3 |

## 3. What are we going to do about it?

| ID | Decision (mitigate / transfer / avoid / accept) | Mitigation | Requirement ID | Ticket |
| --- | --- | --- | --- | --- |
| T01 | Mitigate | Look up the card by ID AND the caller's customer ID from the token; answer 404 for "not yours" | SR-01 | CARD-101 |
| T02 | Mitigate | Mutual TLS to the processor; key in Key Vault, read by managed identity, rotated every 90 days | SR-02 | CARD-102 |
| T03 | Mitigate | Short-lived tokens (5 minutes) bound to the device; refresh tokens rotated; step-up MFA for unfreeze | SR-03 | CARD-103 |
| T04 | Mitigate | Same owner check as T01 on every write; card ID taken from the path, owner from the token only | SR-01 | CARD-101 |
| T05 | Mitigate | Parameterised queries only; SAST rule blocks string-built SQL | SR-04 | CARD-104 |
| T06 | Mitigate | Signed audit event for every status change: who, when, device, before and after state | SR-05 | CARD-105 |
| T07 | Mitigate | Named staff accounts, reason field mandatory, second approver for unfreeze of a card flagged as stolen | SR-05 | CARD-106 |
| T08 | Mitigate | PAN masked to first 6 and last 4 everywhere; log filter drops 13 to 19 digit numbers | SR-06 | CARD-107 |
| T09 | Mitigate | Backups only to private storage with public access denied by Azure Policy | SR-06 | CARD-108 |
| T10 | Mitigate | WAF rate limit 10 requests a minute per customer on /freeze; bot protection on | SR-07 | CARD-109 |
| T11 | Mitigate | 3-second timeout and circuit breaker on processor calls; freeze queued and retried | SR-07 | CARD-110 |
| T12 | Mitigate | Role claim checked in code on every admin route; admin API on a separate internal hostname | SR-03 | CARD-111 |
| T13 | Mitigate | Non-root, read-only container; Kyverno blocks privileged pods; dependency scanning in CI | SR-08 | CARD-112 |
| T14 | Mitigate | Only images signed by the CardHub pipeline are admitted (Kyverno verifyImages) | SR-08 | CARD-113 |

## 4. Did we do a good job?

- Reviewed by AppSec on: 13 December 2026. Every threat with risk 6 or more has a ticket: yes.
- Detection rules created for: T07 (unfreeze without approval), T10 (freeze velocity), T14 (admission denied events).
