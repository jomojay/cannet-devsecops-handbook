# Security requirements: CardHub card controls

Reference answer for PP-01. Each requirement is one rule a tester can prove true or false.

## SR-01 Card access is limited to the card's owner
- **Requirement:** every card endpoint returns or changes data only when the card belongs to the customer in the access token.
- **Source:** threats T01, T04; OWASP API1:2023; PCI DSS 7.2.
- **Acceptance:** `GET /cards/c-200` and `POST /cards/c-200/freeze` with customer A's token both return 404 and change nothing; with customer B's token they return 200.

## SR-02 The processor link uses mutual TLS and a vaulted credential
- **Requirement:** CardHub calls the card processor only over mutual TLS; the API key is read from Key Vault by managed identity and never stored in code, settings or images.
- **Source:** threat T02; PCI DSS 3.6, 8.6.
- **Acceptance:** gitleaks finds no key in the repository; a call without the client certificate is refused; the app setting holds only a Key Vault reference.

## SR-03 Tokens are short-lived and roles are enforced in code
- **Requirement:** access tokens expire after 5 minutes; unfreezing needs step-up MFA; admin routes accept only tokens with the `card.admin` role.
- **Source:** threats T03, T12; OWASP API2 and API5:2023.
- **Acceptance:** a token older than 5 minutes gets 401; a customer token on `/admin/cards/c-100/unfreeze` gets 403.

## SR-04 No dynamic SQL
- **Requirement:** all database access uses parameterised queries or the ORM.
- **Source:** threat T05; OWASP A03:2021.
- **Acceptance:** the SonarQube Cloud quality gate shows 0 SQL injection issues; the payload `' OR 1=1--` in the card search returns 0 extra rows.

## SR-05 Every card status change is attributable
- **Requirement:** each freeze, unfreeze and admin action writes an audit event with actor, time, device or workstation, reason and before and after state, kept 12 months.
- **Source:** threats T06, T07; PCI DSS 10.2.
- **Acceptance:** after an unfreeze, the event appears in Sentinel within 5 minutes with all six fields filled.

## SR-06 Card numbers are never exposed in full
- **Requirement:** responses, errors, logs and backups never contain a full PAN outside the tokenisation service.
- **Source:** threats T08, T09; PCI DSS 3.4.
- **Acceptance:** an automated test searches 1,000 responses and a day of logs for 13 to 19 digit numbers that pass the Luhn check and finds none.

## SR-07 Card controls stay available under abuse and supplier failure
- **Requirement:** /freeze is rate-limited per customer and keeps working when the processor is slow.
- **Source:** threats T10, T11.
- **Acceptance:** the 11th freeze call in a minute gets 429; with the processor delayed 10 seconds, the freeze request returns 202 within 4 seconds and completes when the processor recovers.

## SR-08 Only trusted, unprivileged images run
- **Requirement:** CardHub runs only images signed by its pipeline, as a non-root user with a read-only file system.
- **Source:** threats T13, T14; chapter 11.
- **Acceptance:** an unsigned image and a privileged pod are both denied by the cluster with a Kyverno message.
