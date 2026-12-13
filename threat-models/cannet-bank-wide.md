# CanNet Bank: bank-wide threat model

Source of truth for handbook chapter 04.1. Author: Jamiu Shomoye. Review: every 12 months and on the triggers below.

Chapter 04 taught threat modelling one feature at a time. This chapter applies it to the whole bank. It lists every way into CanNet, what an attacker wants behind each one, the threats that matter, the controls that stop them and the test that proves the controls work. Product teams start their own threat models from the row that matches their system.

## Method

- **Scope:** every product and service in chapter 05.1, the platforms they run on, the people who operate them, the suppliers they depend on, and the pipeline that builds them.
- **Trust zones:** the bank is divided into zones that trust each other to different degrees. Every arrow that crosses a zone boundary is an attack surface.
- **STRIDE per surface:** Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege (chapter 04).
- **Attack paths:** the threats that matter most are chains across several surfaces, so the top paths are drawn end to end with the control that breaks each step.
- **Rating:** likelihood (1 to 5) times impact (1 to 5), where impact 5 means a regulatory notification, customer money lost or card data exposed.

## Trust zones and attack surfaces

See the trust zone diagram in handbook chapter 04.1.

The diagram is a block diagram, not a network map: each block is a zone of trust, and each numbered marker is an attack surface where something less trusted talks to something more trusted. Seventeen surfaces cover the bank.

## Attack surface register

| ID | Attack surface | Entry points | What the attacker wants | Top threats (STRIDE) | Key controls | Proved by |
| --- | --- | --- | --- | --- | --- | --- |
| AS-01 | Mobile app on the customer's device | App binary, local storage, device APIs, deep links | Credentials, session tokens, card data, API secrets | Tampering with the app; reverse engineering; overlay and accessibility malware stealing input (T, I, S) | No secrets in the app; certificate pinning; app attestation (Play Integrity, App Attest); runtime protection; device binding | 13.3 |
| AS-02 | Internet banking web and BFF APIs | Web pages, REST APIs, WebSockets | Accounts, money movement, personal data | Broken object level authorisation; injection; session hijacking; client-side script tampering (S, T, I, E) | WAF; server-side authorisation on every object; CSP and script integrity; secure session handling; rate limits | 13.1, 13.2 |
| AS-03 | Customer identity and authentication | Login, MFA, device enrolment, password reset, phone number change | Account takeover | Credential stuffing; MFA fatigue; SIM swap; reset flow abuse; social engineering of support (S, E) | Risk-based authentication; passkeys and app-based approval instead of SMS; step-up for payee changes; cooling-off periods on new devices and payees | 13.1, 13.3 |
| AS-04 | Open banking and partner APIs | API Management, OAuth endpoints, consent pages | Bulk account data, payment initiation | Stolen client credentials; token replay; excessive data; consent bypass (S, I, E) | OAuth 2.0 with mTLS and certificate-bound tokens; one client per partner; scopes per consent; anomaly detection per partner | 13.2 |
| AS-05 | SME multi-tenant SaaS | Web, APIs, bulk payment file upload, invites | Another tenant's data and payments | Tenant isolation failure; malicious file upload; invite and role abuse (I, E, T) | Tenant ID enforced in every query and in row-level security; file scanning; payment file signing; maker-checker approval | 13.4 |
| AS-06 | Card platform | CardHub APIs, tokenisation, PIN services, processor link, 3-D Secure | Card numbers, PINs, the ability to mint cards or raise limits | Mass card enumeration; limit tampering; PIN exposure; processor link spoofing (I, T, S, E) | PCI spoke isolation; Managed HSM; tokenisation; dual control on limits; mTLS to processor; velocity rules | 13.2, 13.5 |
| AS-07 | Payment rails | SEPA, SWIFT, Faster Payments gateways, bulk payment files | Fraudulent transfers | Payment message tampering; insider-initiated fraudulent payments; SWIFT operator credential theft (T, S, R) | SWIFT Customer Security Programme controls; message signing; maker-checker; sanctions and fraud screening; reconciliation | 13.6 |
| AS-08 | Staff portal and insiders | Atlas, admin tools, support tools | Customer data, overriding decisions, creating payees | Excessive access; data scraping; collusion; screen and data export (I, E, R) | Least privilege by role; Conditional Access on compliant devices; field-level masking; export controls; UEBA; access reviews | 13.1, 14 |
| AS-09 | AI features | CanNet Assist prompts, retrieved documents, credit model inputs and outputs | Data leakage, manipulated decisions | Prompt injection through documents; sensitive data in outputs; model inversion; biased or manipulated credit decisions (T, I, E) | Private Azure OpenAI; content filters; retrieval limited to the user's permissions; output filtering; human decision on credit; model monitoring | 15 |
| AS-10 | Core banking integration | Project Bridge APIs, Service Bus, ExpressRoute | The ledger | Lateral movement from cloud to core; message tampering; replay (T, E, S) | Only Bridge may call the core; firewall on ExpressRoute; message signing and idempotency keys; schema validation | 13.6 |
| AS-11 | Cloud control plane | Azure portal and ARM, AWS console and APIs, Entra ID | Total control of the estate | Stolen admin session; consent phishing; privileged role abuse; policy tampering (S, E, T) | PIM with approval; phishing-resistant MFA; Conditional Access; Azure Policy deny; break-glass monitoring; Defender for Cloud | 13.5 |
| AS-12 | Kubernetes and containers | Kubernetes API, workloads, nodes, registries | Run code next to card or payment services | Exposed API server; privileged pods; container escape; unsigned images (E, T) | Private clusters; Entra RBAC; Kyverno baseline and signature verification; Defender for Containers runtime alerts | 13.5 |
| AS-13 | Data stores and keys | Databases, storage, Key Vault, Managed HSM, backups | Bulk personal and card data, keys | Public exposure; over-privileged service accounts; backup theft; key export (I, T) | Private endpoints; Entra-only authentication; customer-managed keys; immutable backups; HSM custody | 13.5 |
| AS-14 | Software supply chain and CI/CD | Repositories, pipelines, dependencies, actions, images, build runners | Code that the bank signs and ships for the attacker | Malicious dependency; compromised action or tool; stolen developer token; pipeline secret theft; bypassing review (T, E, S) | Rulesets and required workflow; pinned actions; SBOM and Dependency-Track; OIDC; signed images and provenance | 07.1, 08 |
| AS-15 | Third-party SaaS and suppliers | Card processor, KYC provider, SolarWinds Service Desk, SonarQube Cloud, bureaus | Bank data held by suppliers; a trusted path into the bank | Supplier breach; over-broad integration tokens; malicious updates (I, S, T) | DORA third-party register; security review before onboarding; least-privilege integrations; contract clauses; exit plans | 13.4 |
| AS-16 | Customer support channels | Call centre, chat, email, SMS | Account changes by impersonating customers | Social engineering; SIM swap support; fake bank messages to customers (S) | Strong caller verification; no reset by phone without in-app confirmation; DMARC enforcement; customer awareness | 13.6 |
| AS-17 | Corporate endpoints and email | Staff laptops, email, collaboration tools | A foothold inside with staff credentials | Phishing; malware; token theft from browsers (S, E, I) | Defender for Endpoint; managed browsers; phishing-resistant MFA; token protection; attack simulation training | 14 |

## The attack paths that matter most

Single weaknesses rarely sink a bank. Chains do. These four paths are the ones CanNet's red team and threat intelligence rate highest; each block shows where the chain is broken.

See the attack path diagram in handbook chapter 04.1.

## Top ten threats, rated

| Rank | Threat | Surfaces | Likelihood | Impact | Score | Owner |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account takeover leading to fraudulent payments | AS-03, AS-02, AS-07 | 5 | 4 | 20 | Head of Digital Fraud |
| 2 | Broken object level authorisation exposing other customers' data | AS-02, AS-04, AS-05 | 4 | 5 | 20 | AppSec lead |
| 3 | Software supply chain compromise shipping malicious code | AS-14 | 3 | 5 | 15 | DevSecOps lead |
| 4 | Partner credential theft and bulk data extraction | AS-04, AS-15 | 3 | 5 | 15 | Open API product owner |
| 5 | Cloud admin compromise | AS-11, AS-17 | 3 | 5 | 15 | Cloud platform lead |
| 6 | Insider fraud through staff tools | AS-08, AS-07 | 3 | 4 | 12 | Head of Operations Risk |
| 7 | Card data exposure from the card platform | AS-06, AS-13 | 2 | 5 | 10 | CardHub product owner |
| 8 | Prompt injection leading to data leakage from the AI assistant | AS-09 | 3 | 3 | 9 | AI governance lead |
| 9 | Tenant isolation failure in SME banking | AS-05 | 2 | 4 | 8 | CanNet Business product owner |
| 10 | Cloud to core lateral movement | AS-10 | 2 | 4 | 8 | Core integration lead |

Scores of 15 or more need a named owner, a treatment plan in the risk register and a scenario in the annual red team or threat-led penetration test (TLPT under DORA).

## Keeping the model alive

- **Where it lives:** `threat-models/cannet-bank-wide.md` in the companion repository, reviewed by pull request like code.
- **When it changes:** a new product or channel; a new supplier with access to bank data; a significant incident anywhere in the sector; a new class of attack (for example a new AI attack technique); and at least every 12 months.
- **Who signs it:** the CISO, the Head of DevSecOps and the business owners of the top five threats.
- **How product teams use it:** each feature threat model (chapter 04) starts by naming its attack surface IDs, so the bank-wide picture and the feature pictures stay linked.

## Checklist

- [ ] I can name the trust zones and explain why each boundary is an attack surface.
- [ ] I can find the row for any system I work on and name its controls and the test that proves them.
- [ ] I can draw the four attack paths and the control that breaks each.
- [ ] I know when the bank-wide model must be updated, and who signs it.
