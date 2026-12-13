# Threat model: CanNet Bank as built

Handbook PP-01. Reference answer: compare with yours only after your own version passes the checker.
Finding a threat this answer missed is worth more than matching it.

## 1. What are we working on?

- **Scope:** the whole bank as recorded in `as-built-facts.md`, components C01 to C19 and flows F01 to F16.
- **Assets:** card numbers and card keys (C05, C10, C11); the ledger and payment gateways (C14); customer personal and KYC data (C09, C10); control of the cloud estate (C17, C16); the evidence needed to prove what happened (C15).
- **Entry points:** F01, F02, F03 and F04 (customers and anyone on the internet); F05 (partners); F09 (the AI provider, outbound with customer data); F13 (administrators); F12 (pipelines); F14 (the AWS subsidiary); F16 (the card processor).
- **Trust boundaries:**
  - **B1 Internet to Azure:** devices, partners and attackers on one side; anything CanNet runs on the other. Every public endpoint sits on this line.
  - **B2 Application to data:** apps on one side, databases, storage and keys on the other. Only the owning app's identity should cross.
  - **B3 Rest of the estate to the card platform:** CardHub and its keys are in PCI DSS scope; nothing else should reach them.
  - **B4 Azure to the core:** cloud workloads on one side, the ledger and payment gateways on the other.
  - **B5 Administrators and pipelines to the control plane:** whoever crosses here can change everything.
  - **B6 CanNet to third parties:** the AI provider, the card processor and partners are outside our control; we trust credentials and contracts, not their networks.
  - **B7 Azure group to the AWS subsidiary:** a second cloud with its own identities.

## 2. What can go wrong?

| ID | Component or flow | STRIDE | Threat | Likelihood (1-3) | Impact (1-3) | Risk |
| --- | --- | --- | --- | --- | --- | --- |
| T01 | F02, F04: internet to C03 and C04 default hostnames | T | An attacker sends injection and bot traffic straight to the default hostnames, so the WAF (C02) never sees it | 3 | 3 | 9 |
| T02 | C09 databases, F07 | I | An attacker on the internet password-sprays the SQL logins on the public database endpoints; one weak or leaked app password reads every customer record | 2 | 3 | 6 |
| T03 | C17, F13: cloud administration | S | One phished password for a shared admin account without MFA gives standing Owner and Global Administrator rights | 3 | 3 | 9 |
| T04 | C17 shared admin accounts | R | A destructive or fraudulent change is made from `cnb-admin3` and nobody can say which person did it | 3 | 2 | 6 |
| T05 | C12 one flat virtual network | E | An attacker who compromises any app, for example CanNet Business, reaches CardHub and every database on any port | 2 | 3 | 6 |
| T06 | F06: internet banking to CardHub over HTTP 80 | I | A foothold in any workload on C12 reads card details and the CardHub API key in clear text | 2 | 3 | 6 |
| T07 | C03 to C06 app settings | I | Database passwords and API keys in app settings are read by anyone with Contributor rights or a pipeline credential, and reused | 2 | 3 | 6 |
| T08 | C10 key file, C11, F08 | I | An app team lead, or anyone with the storage shared key, takes the card encryption key and decrypts stored card numbers | 2 | 3 | 6 |
| T09 | F05, C06 Partner API | S | A key leaked by one partner lets anyone act as any of the partners sharing that tier key, and CanNet cannot tell partners apart | 3 | 3 | 9 |
| T10 | F11, C13 ExpressRoute | E | From any Azure foothold an attacker reaches the core ledger and payment gateways, because nothing filters the path | 2 | 3 | 6 |
| T11 | C15 logging | R | A breach older than 30 days, or on the 60% of resources without diagnostics, leaves no evidence; CanNet misses its regulator deadline and cannot prove what happened | 3 | 2 | 6 |
| T12 | C16, F12 pipelines | T | A stolen developer token pushes straight to main, or the leaked 2-year client secret deploys changes with Owner rights | 2 | 3 | 6 |
| T13 | C07, F09 CanNet Assist | I | Customer KYC documents are sent to a public AI provider outside the bank's jurisdiction (outside the EU, or outside Nigeria in the Nigeria edition), kept under its terms and possibly used for training | 3 | 2 | 6 |
| T14 | C18, F14 AWS subsidiary | E | An attacker in the AWS account moves over the any-port VPN into Azure; no team watches both clouds' logs together | 2 | 3 | 6 |
| T15 | C05 CardHub AKS API server | E | A stolen kubeconfig or admin credential gives cluster admin on the card platform from anywhere on the internet | 2 | 3 | 6 |
| T16 | F16, C19 card processor | S | A leaked processor API key lets an attacker call the processor as CanNet and freeze, unfreeze or query cards | 1 | 3 | 3 |
| T17 | F03, C05 CardHub public IP | D | A bot floods CardHub's public endpoint, which has no WAF or rate limit, and customers cannot freeze a stolen card | 2 | 2 | 4 |
| T18 | C07 CanNet Assist | T | An instruction hidden in an uploaded KYC document makes Assist reveal another customer's data to staff | 2 | 2 | 4 |

## 3. What are we going to do about it?

| ID | Decision (mitigate / transfer / avoid / accept) | Control in the hardened design | Requirement ID | Ticket |
| --- | --- | --- | --- | --- |
| T01 | Mitigate | Front Door Premium with WAF in front of every public app; origins accept only Front Door traffic over Private Link; default hostnames disabled | SR-01 | ARCH-101 |
| T02 | Mitigate | Private endpoints only, public network access off, Entra-only authentication (no SQL logins) | SR-02 | ARCH-102 |
| T03 | Mitigate | Named admin accounts, phishing-resistant MFA, Privileged Identity Management with approval; monitored break-glass accounts | SR-03 | ARCH-103 |
| T04 | Mitigate | Named accounts only; every PIM activation needs a reason and is logged to Sentinel | SR-03 | ARCH-104 |
| T05 | Mitigate | Hub and spoke: Azure Firewall Premium in the hub; one spoke per product; CardHub alone in the PCI spoke | SR-04 | ARCH-105 |
| T06 | Mitigate | TLS 1.2 or later everywhere and mutual TLS inside AKS | SR-05 | ARCH-106 |
| T07 | Mitigate | Managed identities and Key Vault references; no secret values in app settings | SR-05 | ARCH-107 |
| T08 | Mitigate | Card keys in Managed HSM under dual control, not exportable; key file deleted; batch uses the HSM | SR-06 | ARCH-108 |
| T09 | Mitigate | API Management with OAuth 2.0, mutual TLS and certificate-bound tokens; one client per partner, narrow scopes | SR-07 | ARCH-109 |
| T10 | Mitigate | ExpressRoute traffic forced through the hub firewall; only Project Bridge may call the core, only on listed APIs | SR-04 | ARCH-110 |
| T11 | Mitigate | Every source into Microsoft Sentinel with 12 months retention, enforced by Azure Policy; 24/7 SOC | SR-08 | ARCH-111 |
| T12 | Mitigate | Rulesets on every repository, OIDC federation instead of client secrets, signed images and admission control | SR-09 | ARCH-112 |
| T13 | Mitigate | Azure OpenAI in a region the DPO approves, over a private endpoint; no training on prompts; prompts and outputs logged | SR-10 | ARCH-113 |
| T14 | Mitigate | AWS sign-in federated to Entra ID; CloudTrail into Sentinel; VPN terminated on the hub firewall with listed ports only | SR-08 | ARCH-114 |
| T15 | Mitigate | Private AKS cluster, Entra RBAC, no local accounts | SR-04 | ARCH-115 |
| T16 | Mitigate | Mutual TLS to the processor; key in Key Vault read by managed identity, rotated every 90 days | SR-05 | ARCH-116 |
| T17 | Mitigate | CardHub reached only through Front Door, with WAF rate limits and bot protection | SR-01 | ARCH-117 |
| T18 | Transfer | Handled by the AI guardrails project (PP-10): documents labelled as data, output redaction | SR-10 | ARCH-118 |

## 4. Did we do a good job?

- Reviewed by: AppSec and the platform team on 13 December 2026. Every threat with risk 6 or more has a ticket: yes.
- Detection rules needed for: T03 (admin sign-in without MFA), T04 (PIM activation outside change window), T10 (any flow to the core not from Project Bridge), T12 (deployment not from a signed pipeline run).

## 5. Coverage against the known weaknesses

| Weakness | Known weakness (chapter 05.1) | My threat IDs |
| --- | --- | --- |
| W1 | Shared admin accounts, no just-in-time elevation, MFA gaps | T03, T04 |
| W2 | WAF on one public app; default hostnames reachable | T01, T17 |
| W3 | One flat virtual network | T05, T15 |
| W4 | Plain HTTP between services; keys in app settings | T06, T07 |
| W5 | Public databases and storage with SQL logins | T02 |
| W6 | Card keys held by application teams | T08 |
| W7 | Partners on static API keys | T09 |
| W8 | ExpressRoute any-to-any | T10 |
| W9 | 30-day logs, no SIEM | T11 |
| W10 | No branch policy; long-lived pipeline secrets | T12 |
| W11 | AI assistant sends customer data to a public AI API | T13, T18 |
| W12 | AWS subsidiary with its own identities and logs | T14 |
