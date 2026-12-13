# Threat model: CardHub, virtual USD card

Worked example from handbook chapter 04. Tier T0, PCI DSS scope.

## Data flow
Customer app (untrusted phone) -> Azure Front Door WAF (internet boundary) -> Mobile BFF ->
CardHub API (CDE boundary) -> card vault (encrypted PAN, tokens) and Managed HSM (keys);
CardHub -> card processor (external, mTLS).

## Threats

| ID | STRIDE | Threat | L | I | Risk | Mitigation | Requirement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T1 | S | Credential stuffing or SIM swap takes over the account and creates cards | 3 | 3 | 9 High | Device binding, step-up for card creation, bot rules | CNB-AUTH-04, CNB-TXN-02 |
| T2 | E, I | BFF passes an unchecked card ID; attacker reveals another customer's card | 2 | 3 | 6 High | CardHub re-checks ownership from the token | CNB-API-11 |
| T3 | D, E | Scripted creation of many virtual cards to launder funds | 2 | 3 | 6 High | 2 per 24 hours, Sentinel rule `virtual-card-velocity.kql`, fraud queue | CNB-CARD-09 |
| T4 | I | Card numbers readable by a DBA or backup thief | 1 | 3 | 3 Medium | Field-level encryption, keys in Managed HSM | CNB-CARD-02 |
| T5 | S, T | Forged processor callback activates a card | 1 | 3 | 3 Medium | mTLS with pinned certificate, signed payloads, 5-minute replay window | CNB-INT-03 |

Reviewed by AppSec. All High threats ticketed. Detection for T3 live in Sentinel.
