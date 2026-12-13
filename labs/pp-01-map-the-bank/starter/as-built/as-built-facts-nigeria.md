# CanNet Bank as built: architecture discovery notes

Handbook PP-01, Nigeria edition. This is what the architecture team found when they inventoried the bank in January 2026.
It records facts, not judgements: nobody has marked what is wrong. That is your job.

Use the IDs in your threat model: name a component (`C01`) or a flow (`F01`) in every threat row.
The diagram `as-built.mmd` in this folder shows the same components and flows.

## Business context

- Retail and SME bank, licensed by the Central Bank of Nigeria; 4 million retail customers and 60,000 SMEs.
- Card products (Verve and Mastercard, naira and dollar cards) are in PCI DSS scope. Payments run over NIP, SWIFT and the domestic card switch.
- An EU remittance subsidiary, CanNet Remit Europe, runs on AWS and serves EU customers.
- Regulators expect incidents to be detected, reported within hours and explained with evidence.

## Components

| ID | Component | Facts recorded |
| --- | --- | --- |
| C01 | CanNet Mobile app and web browser | Run on customers' own devices on the internet |
| C02 | Application Gateway WAF v2 | Deployed in front of the internet banking web app only. Detection mode was switched to Prevention in 2025 |
| C03 | Internet banking web app and BFF API | Azure App Service. Public network access on. Default hostname `cnb-ib-prod.azurewebsites.net` resolves and answers on the internet |
| C04 | CanNet Business (SME multi-tenant SaaS) | Azure Container Apps. External ingress on the default hostname `cnb-biz.<region>.azurecontainerapps.io` |
| C05 | CardHub API (card controls, card numbers) | AKS cluster with a public Kubernetes API server. Ingress through a public load balancer IP. Stores full card numbers (PAN) |
| C06 | Partner API (open banking and fintech partners) | App Service. Partners send a static key in the `x-api-key` header. Keys never expire; one key is shared per partner tier, 3 keys for 140 partners |
| C07 | CanNet Assist (staff AI assistant) | Container App used by KYC and service staff. Sends the staff question plus retrieved customer documents to a public AI provider's API hosted outside Nigeria |
| C08 | Atlas staff portal | Internal web app used by 1,200 staff for KYC, lending and service. Reached over the corporate VPN |
| C09 | Databases | Azure SQL and PostgreSQL Flexible Server. Public network access on with the rule "Allow Azure services". SQL authentication: one login per application, password in each app's settings |
| C10 | Storage accounts | Statements, KYC documents and batch files. Public network access on. Shared key access on. One container holds an exported card key file used by the nightly batch |
| C11 | Key Vault for application secrets and card keys | One vault per application team. Card encryption keys stored as secrets. App team leads hold Key Vault Administrator |
| C12 | Production virtual network | One virtual network, 10.20.0.0/16, holds every app, database private IP and CardHub. NSGs allow VirtualNetwork to VirtualNetwork on any port |
| C13 | ExpressRoute circuit | Connects the Azure network to the Lagos data centre. Routes 10.0.0.0/8 in both directions. No firewall on the path |
| C14 | Core banking (Lagos data centre) | Legacy ledger and payment gateways (NIP, SWIFT, domestic card switch). Project Bridge exposes selected core APIs |
| C15 | Logging | Log Analytics workspace with 30-day retention. Diagnostic settings enabled on about 40% of resources. No SIEM. Alerts go to a shared mailbox |
| C16 | CI/CD | GitHub Enterprise. No branch protection on most repositories. Each pipeline signs in to Azure with a service principal client secret stored as a GitHub secret, valid for 2 years, Owner on the subscription |
| C17 | Cloud administration | Six shared accounts (`cnb-admin1` to `cnb-admin6`) with standing Owner and Global Administrator rights. MFA not enforced for three of them or for service accounts |
| C18 | CanNet Remit Europe on AWS eu-west-1 | Separate AWS organisation with its own IAM users and its own CloudTrail. Nobody at group level reviews its logs. Site-to-site VPN to the Azure network |
| C19 | Card processor (third party) | Authorises and settles card transactions. CardHub calls it with a static API key |

## Flows

| ID | From | To | Protocol and port | How the caller is authenticated | Data carried |
| --- | --- | --- | --- | --- | --- |
| F01 | C01 Customers | C02 WAF, then C03 | HTTPS 443 | Customer login, OAuth tokens | Accounts, payments, personal data |
| F02 | C01 Customers (or anyone) | C03 default hostname, directly | HTTPS 443 | Same as F01 once logged in; nothing before that | Same as F01 |
| F03 | C01 Customers | C05 CardHub public IP | HTTPS 443 | Customer OAuth token | Card details, freeze and unfreeze |
| F04 | C01 SME customers | C04 default hostname | HTTPS 443 | Tenant user login | Invoices, payroll, bulk payment files |
| F05 | Fintech partners | C06 Partner API | HTTPS 443 | Static `x-api-key` | Account data, payment initiation |
| F06 | C03 | C05 CardHub | HTTP 80 inside C12 | API key from app settings | Card details |
| F07 | C03, C04, C05, C06 | C09 databases | TDS 1433 and PostgreSQL 5432 | SQL logins, passwords in app settings | All customer and card data |
| F08 | C05 and the nightly batch | C11 Key Vault and C10 key file | HTTPS 443 | Team access policies; storage shared key | Card encryption keys |
| F09 | C07 CanNet Assist | Public AI provider API | HTTPS 443 | Provider API key | Staff questions, customer KYC documents |
| F10 | Staff | C08 Atlas, then C07 | HTTPS over VPN | Corporate login | Customer records |
| F11 | C12 Azure network | C14 core banking | Any protocol over C13 | Network location only | Ledger, payments |
| F12 | C16 pipelines | Azure Resource Manager | HTTPS 443 | Client secret, Owner role | Deployments, configuration |
| F13 | C17 administrators | Azure portal and Entra ID | HTTPS 443 | Shared account password, MFA on three of six | Total control of the estate |
| F14 | C18 AWS subsidiary | C12 Azure network | IPsec VPN, any port | Pre-shared key | Payments data, internal APIs |
| F15 | All components | C15 Log Analytics | HTTPS 443 | Diagnostic settings, where enabled | Logs and metrics |
| F16 | C05 CardHub | C19 card processor | HTTPS 443 | Static API key in app settings | Card authorisations, status changes |

## Diagram

The same picture as `as-built-nigeria.mmd`, drawn here so GitHub renders it.

```mermaid
flowchart LR
  subgraph Internet
    cust["C01 Customers: mobile and web"]
    partner[Fintech partners]
    ai["Public AI provider API (outside Nigeria)"]
  end
  admins["C17 Admins: shared accounts cnb-admin1 to 6"]
  pipe["C16 GitHub pipelines: client secret, Owner"]
  subgraph Azure["Azure South Africa North: C12 one virtual network 10.20.0.0/16"]
    waf["C02 Application Gateway WAF"]
    ib["C03 Internet banking (App Service, default hostname on)"]
    biz["C04 CanNet Business (Container Apps, default hostname)"]
    cardhub["C05 CardHub API (AKS, public API server)"]
    api["C06 Partner API (x-api-key)"]
    assist["C07 CanNet Assist"]
    atlas["C08 Atlas staff portal"]
    sql[("C09 Databases: public access on, SQL logins")]
    blob[("C10 Storage: public access on, shared key")]
    kv["C11 Key Vaults per team: card keys as secrets"]
    logs["C15 Log Analytics: 30 days, 40% of resources"]
  end
  subgraph Lagos["Lagos data centre"]
    core["C14 Core banking and payment gateways"]
  end
  subgraph AWS["AWS eu-west-1"]
    us["C18 CanNet Remit Europe: own IAM users, own CloudTrail"]
  end
  proc["C19 Card processor"]
  cust -->|F01 HTTPS| waf --> ib
  cust -->|F02 HTTPS to default hostname| ib
  cust -->|F03 HTTPS to public IP| cardhub
  cust -->|F04 HTTPS to default hostname| biz
  partner -->|F05 static key| api
  ib -->|F06 HTTP 80, key in settings| cardhub
  ib -->|F07 SQL login| sql
  biz -->|F07| sql
  cardhub -->|F07| sql
  api -->|F07| sql
  cardhub -->|F08 team access| kv
  cardhub -->|F08 key file| blob
  atlas -->|F10| assist
  assist -->|F09 prompts with customer documents| ai
  Azure ---|F11 ExpressRoute 10.0.0.0/8 both ways| core
  pipe -->|F12 client secret| Azure
  admins -->|F13 password, MFA on 3 of 6| Azure
  us ---|F14 site-to-site VPN, any port| Azure
  cardhub -->|F16 static API key| proc
  ib -.->|F15 where enabled| logs
```
