# Security requirements: CanNet Bank hardening

Reference answer for PP-01. Each requirement is one rule a tester can prove true or false.

## SR-01 Every public app is reachable only through the WAF
- **Requirement:** each internet-facing app accepts traffic only from Front Door with WAF in Prevention mode, bot protection and rate limits; default platform hostnames and public IPs do not answer.
- **Source:** threats T01, T17; PCI DSS 6.4.2.
- **Acceptance:** `curl -sI https://cnb-ib-prod.azurewebsites.net` returns 403 or does not resolve; the same request through Front Door returns 200; a request containing `' OR 1=1--` through Front Door is blocked and logged; 30 requests a minute to `/freeze` from one client are rate limited.

## SR-02 Data stores are private and use Entra authentication
- **Requirement:** databases and storage accounts have public network access disabled, are reached only through private endpoints, and accept only Entra ID identities.
- **Source:** threat T02; PCI DSS 1.3, 8.3.
- **Acceptance:** a connection attempt to the database's public name from the internet times out; Azure Policy reports 0 non-compliant data stores for "public network access should be disabled"; a SQL login is refused.

## SR-03 Administration is named, just in time and phishing resistant
- **Requirement:** no shared administrator accounts exist; privileged roles are eligible only, activated through PIM with approval and a reason, for at most 4 hours, with phishing-resistant MFA.
- **Source:** threats T03, T04; PCI DSS 8.2.2, 8.4.
- **Acceptance:** Entra ID shows 0 permanent Owner or Global Administrator assignments apart from two monitored break-glass accounts; signing in to `cnb-admin1` fails because the account is deleted; a PIM activation without a reason is rejected.

## SR-04 Network paths are deny by default
- **Requirement:** all traffic between spokes, to the core and to the card platform passes the hub firewall and is denied unless listed; CardHub runs alone in the PCI spoke on a private AKS cluster; only Project Bridge may reach the core, only on its listed APIs.
- **Source:** threats T05, T10, T15; PCI DSS 1.2, 1.3.
- **Acceptance:** from a test pod in the CanNet Business spoke, connections to CardHub and to a core IP are refused and appear as denied in the firewall log; `kubectl` against the CardHub cluster from the internet fails to connect.

## SR-05 Service connections are encrypted and secret-free
- **Requirement:** every service-to-service connection uses TLS 1.2 or later (mutual TLS inside AKS and to the card processor); apps authenticate with managed or workload identities; app settings hold no secret values, only Key Vault references.
- **Source:** threats T06, T07, T16; PCI DSS 4.2, 8.6.
- **Acceptance:** an HTTP request on port 80 between services is refused; a scan of all app settings with gitleaks finds 0 secrets; a call to the processor without the client certificate fails.

## SR-06 Card keys never leave the HSM
- **Requirement:** card encryption keys live in Managed HSM, are not exportable, and every key operation needs two named custodians; no key material exists in storage, files or Key Vault secrets.
- **Source:** threat T08; PCI DSS 3.6, 3.7.
- **Acceptance:** an export request for the card key fails; a search of storage accounts and vaults for key material finds nothing; the HSM audit log shows two approvers for the last key rotation.

## SR-07 Each partner has its own strong credential
- **Requirement:** partners call APIs through API Management with OAuth 2.0 client credentials bound to a mutual TLS certificate; one client per partner; scopes limited to the partner's contract; static API keys are rejected.
- **Source:** threat T09; OWASP API2:2023; FAPI 2.0 security profile for open banking.
- **Acceptance:** a request with an `x-api-key` header and no token gets 401; a token used from a different certificate gets 401; the APIM report lists 140 distinct partner clients.

## SR-08 Every source is logged, kept and correlated, in both clouds
- **Requirement:** every Azure resource and the AWS organisation send logs to Microsoft Sentinel; retention is 12 months; AWS sign-in is federated to Entra ID.
- **Source:** threats T11, T14; PCI DSS 10.5; regulator incident reporting rules.
- **Acceptance:** Azure Policy reports 0 resources without diagnostic settings; a CloudTrail event from the AWS account appears in Sentinel within 15 minutes; an AWS IAM user sign-in is impossible because IAM users are removed.

## SR-09 Only reviewed, signed changes reach production
- **Requirement:** every repository has a ruleset requiring pull requests, review and passing security checks; pipelines sign in with OIDC federation and hold no cloud secrets; production admits only images signed by the pipeline.
- **Source:** threat T12; PCI DSS 6.5.
- **Acceptance:** a direct push to `main` is rejected; the subscription has 0 service principals with client secrets used by pipelines; an unsigned image is denied by admission control.

## SR-10 AI features keep customer data in approved boundaries
- **Requirement:** CanNet Assist uses an AI service in a region approved by the DPO, over a private endpoint, with no training on prompts; prompts and outputs are logged; retrieved documents are treated as data, not instructions.
- **Source:** threats T13, T18; GDPR and NDPA cross-border transfer rules; EU AI Act transparency duties.
- **Acceptance:** outbound traffic from Assist to any public AI endpoint is blocked by the firewall; the AI resource shows public network access disabled; the PP-10 attack suite reports 0 of 3 attacks succeeding.
