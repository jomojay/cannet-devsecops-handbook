# Threat model: CanNet Bank as built

Handbook PP-01. You are given the architecture (`as-built/as-built.mmd` and `as-built/as-built-facts.md`); you are not
told what is wrong with it. Worked rows T01 and T02 are done for you; write T03 onwards yourself.

## 1. What are we working on?

- **Scope:** the whole bank as recorded in `as-built-facts.md`, components C01 to C19 and flows F01 to F16.
- **Assets:** TODO list what an attacker would want, most valuable first (hint: start with what a regulator would ask about).
- **Entry points:** TODO list every flow an outsider can start from the internet or a third party (hint: there are at least six).
- **Trust boundaries:** TODO name each place where trust changes, as B1, B2 ... with one line on what is trusted on each
  side (hint: internet to Azure is one; there are at least five more).

## 2. What can go wrong?

| ID | Component or flow | STRIDE | Threat | Likelihood (1-3) | Impact (1-3) | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| T01 | F02, F04: internet to C03 and C04 default hostnames | T | An attacker sends injection and bot traffic straight to the default hostnames, so the WAF (C02) never sees it | 3 | 3 | 9 |
| T02 | C09 databases, F07 | I | An attacker on the internet password-sprays the SQL logins on the public database endpoints; one weak or leaked app password reads every customer record | 2 | 3 | 6 |
| T03 | TODO | TODO | TODO | | | |

## 3. What are we going to do about it?

| ID | Decision (mitigate / transfer / avoid / accept) | Control in the hardened design | Requirement ID | Ticket |
| --- | --- | --- | --- | --- |
| T01 | Mitigate | Front Door Premium with WAF in front of every public app; origins accept only Front Door traffic over Private Link; default hostnames disabled | SR-01 | ARCH-101 |
| T02 | Mitigate | Private endpoints only, public network access off, Entra-only authentication (no SQL logins) | SR-02 | ARCH-102 |

## 4. Did we do a good job?

- Reviewed by: TODO on TODO. Every threat with risk 6 or more has a ticket: TODO yes or no.
- Detection rules needed for: TODO.

## 5. Coverage against the known weaknesses

Fill this in only after you have finished sections 1 to 4 and your hardened diagram (step 9). Then open chapter 05.1,
copy each weakness's short name into column 2, and write which of your threats found it, or `missed` and why.

| Weakness | Known weakness (chapter 05.1) | My threat IDs |
| --- | --- | --- |
| W1 | TODO | TODO |
| W2 | TODO | TODO |
| W3 | TODO | TODO |
| W4 | TODO | TODO |
| W5 | TODO | TODO |
| W6 | TODO | TODO |
| W7 | TODO | TODO |
| W8 | TODO | TODO |
| W9 | TODO | TODO |
| W10 | TODO | TODO |
| W11 | TODO | TODO |
| W12 | TODO | TODO |
