# Threat model: CardHub card controls (freeze, unfreeze, view card)

Handbook PP-01. Worked rows T01 and T02 are done for you; write T03 onwards yourself.

## 1. What are we building?

- **Purpose:** customers view their cards and freeze or unfreeze them from the CanNet Mobile app.
- **Users:** retail customers (internet), CanNet support staff (internal), the card processor (third party).
- **Data:** card number (PAN, PCI DSS), card status, customer ID. **Tier:** 0 (card platform).
- **Trust boundaries:** TODO name each one (hint: there are four places where trust changes).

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
| T03 | TODO | TODO | TODO | | | |

## 3. What are we going to do about it?

| ID | Decision (mitigate / transfer / avoid / accept) | Mitigation | Requirement ID | Ticket |
| --- | --- | --- | --- | --- |
| T01 | Mitigate | Look up the card by ID AND the caller's customer ID from the token; answer 404 for "not yours" | SR-01 | CARD-101 |
| T02 | Mitigate | Mutual TLS to the processor; key in Key Vault, read by managed identity, rotated every 90 days | SR-02 | CARD-102 |

## 4. Did we do a good job?

- Reviewed by AppSec on: TODO. Every threat with risk 6 or more has a ticket: TODO yes or no.
- Detection rules created for: TODO.
