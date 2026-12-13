# Security requirements: CardHub card controls

Each requirement: one rule, written so a tester can prove it true or false. SR-01 is done for you.

## SR-01 Card access is limited to the card's owner
- **Requirement:** every card endpoint returns data only when the card belongs to the customer in the access token.
- **Source:** threat T01; OWASP API1:2023; PCI DSS 7.2.
- **Acceptance:** calling `GET /cards/c-200` with customer A's token returns 404 and no card data; the same call with customer B's token returns 200.

## SR-02 TODO
- **Requirement:** TODO
- **Source:** TODO
- **Acceptance:** TODO
