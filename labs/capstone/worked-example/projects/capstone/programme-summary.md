# CanNet security programme: summary

Worked example by a fictional learner, built only from real outputs of the handbook's lab kits.

| # | Weakness as built | Closed by | Control you built | Evidence | Residual risk |
| --- | --- | --- | --- | --- | --- |
| W1 | Shared admin accounts, no just-in-time elevation | PP-06 | Eligible-only admin roles with approval and alerting; two monitored break-glass accounts | projects/PP-06-identity-and-secrets/pim-design.md | Design only: PIM needs an Entra ID P2 licence not held in the lab |
| W2 | WAF on one of four public apps | PP-05 | WAF policy (Microsoft Default Rule Set 2.1, bot manager) deployed as code for every public app | projects/PP-05-secure-landing-zone/evidence/checkov-clean.txt | Front Door itself not deployed in the lab; policy is ready to attach |
| W3 | One flat virtual network | PP-05 | Hub and spoke with Azure Firewall; CardHub alone in the PCI spoke; all spoke traffic routed to the firewall | projects/PP-05-secure-landing-zone/evidence/checkov-clean.txt | Only one application spoke built; others follow the same module |
| W4 | Plain HTTP and keys in app settings | PP-06 | HTTPS only, TLS 1.2 minimum; app reads its key from Key Vault by managed identity | projects/PP-06-identity-and-secrets/evidence/managed-identity-tests.txt | Mutual TLS inside AKS not built in the lab |
| W5 | Public databases and storage | PP-05 | Azure Policy denies public network access on Key Vault, storage, SQL and web apps | projects/PP-05-secure-landing-zone/evidence/guardrails.txt | Applies to new resources; existing ones are reported, not removed |
| W6 | Card keys held by application teams | PP-06 | Secrets only in Key Vault (RBAC mode, purge protection); no human holds them | projects/PP-06-identity-and-secrets/evidence/oidc-setup.txt | Managed HSM with dual control is the production design, not built in the lab |
| W7 | Partner APIs with static keys and weak authorisation | PP-08 | Owner check on every object, role from the user store, OTP attempt limit, amount validation; retested | projects/PP-08-pentest-a-bank-api/evidence/retest-after.txt | Mutual-TLS partner onboarding (chapter 13.2) not built |
| W8 | ExpressRoute any-to-any to the core | PP-05 | All spoke traffic forced through the hub firewall by route tables | projects/PP-05-secure-landing-zone/evidence/checkov-clean.txt | No ExpressRoute in the lab; firewall rules for Project Bridge only on paper |
| W9 | 30-day logs, no SIEM correlation | PP-09 | Two Sentinel rules (break-glass, guardrail tampering), linted and triggered; runbook | projects/PP-09-detect-and-respond/evidence/kql-lint.txt | Retention set by the lab workspace, not the 12-month standard |
| W10 | No branch policy; pipelines hold secrets; unsigned images | PP-02, PP-03, PP-07 | Rulesets proven by six blocked bypasses; four gates in CI; OIDC; only signed, hardened pods admitted | projects/PP-02-lock-the-main-branch/evidence/bypass-results.csv; projects/PP-03-secure-pipeline/evidence/green-all-gates.txt; projects/PP-07-container-trust/evidence/kyverno-apply.txt | Organisation workflows rule needs GitHub Team; repository rulesets used instead |
| W11 | AI assistant leaks customer data | PP-10 | Security-trimmed retrieval, untrusted-document labelling, output redaction; 3 attacks to 0 | projects/PP-10-secure-the-ai-assistant/evidence/attacks-before-after.txt | Tested on a stub model; real-model red team is the next step |
| W12 | US subsidiary watched separately | PP-09 | Regulator clocks for DORA, GDPR, NYDFS and CBN worked out from one timestamp; one SIEM design | projects/PP-09-detect-and-respond/evidence/regulator-clock.txt | AWS logs not connected in the lab |

## The three things I would do next
1. Put Front Door Premium with the WAF policy in front of every public app and switch origins to private links.
2. Connect the AWS subsidiary's CloudTrail to the same Sentinel workspace and move retention to 12 months.
3. Move card keys to Managed HSM with dual control, and add mutual TLS inside AKS.

## Risks I accepted, and why
- Shared key authorisation on the settlement export storage account: needed until the processor supports Entra ID; compensated by 30-day key rotation in Key Vault. Owner: CardHub product owner. Expires: 13 March 2027.
- Repository rulesets instead of the organisation workflows rule: the lab has no GitHub Team plan; CODEOWNERS on .github/ with a named reviewer compensates. Owner: DevSecOps lead. Expires when the bank's organisation moves to Team.
