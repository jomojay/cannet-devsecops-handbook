# Security requirements: CanNet Bank hardening

Handbook PP-01. Each requirement is one rule a tester can prove true or false. SR-01 and SR-02 are worked for you;
write SR-03 onwards from your threat model.

## SR-01 Every public app is reachable only through the WAF
- **Requirement:** each internet-facing app accepts traffic only from Front Door with WAF in Prevention mode; default platform hostnames and public IPs do not answer.
- **Source:** threat T01; PCI DSS 6.4.2; CIS Azure 9.
- **Acceptance:** `curl -sI https://cnb-ib-prod.azurewebsites.net` returns 403 or does not resolve; the same request through Front Door returns 200; a request containing `' OR 1=1--` through Front Door is blocked and logged.

## SR-02 Data stores are private and use Entra authentication
- **Requirement:** databases and storage accounts have public network access disabled, are reached only through private endpoints, and accept only Entra ID identities.
- **Source:** threat T02; PCI DSS 1.3, 8.3.
- **Acceptance:** a connection attempt to the database's public name from the internet times out; Azure Policy reports 0 non-compliant data stores for "public network access should be disabled"; a SQL login is refused.

## SR-03 TODO
- **Requirement:** TODO
- **Source:** TODO
- **Acceptance:** TODO
