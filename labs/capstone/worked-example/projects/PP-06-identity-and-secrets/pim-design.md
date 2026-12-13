# No standing admin: privileged access design for <tenant or lab>

Handbook PP-06 step 7 and chapter 09. One page.

| Role | Scope | Who is eligible | Max duration | Approval | MFA / justification | Alert |
| --- | --- | --- | --- | --- | --- | --- |
| Owner | Subscription | Platform leads group | 2 hours | Second platform lead | Phishing-resistant MFA, ticket ID | Sentinel on every activation |
| Contributor | CardHub resource group | CardHub squad leads | 4 hours | None | MFA, ticket ID | Activation logged |
| Key Vault Secrets Officer | CardHub Key Vault | CardHub on-call | 1 hour | AppSec | MFA, incident ID | Sentinel |
| Global Administrator | Tenant | 2 break-glass accounts only (not eligible: permanent, excluded from Conditional Access, hardware keys in a safe) | n/a | n/a | n/a | Alert on ANY sign-in (detections/break-glass-sign-in.kql) |

## Rules
- Nobody holds a privileged role permanently except the two break-glass accounts.
- Pipelines use workload identities (OIDC), never a person's account.
- Access reviews every quarter: remove eligibility that was not used.

## If PIM is not licensed in your tenant
Describe what you would configure, and what you did instead (for example: a separate admin account, removed when not needed).
