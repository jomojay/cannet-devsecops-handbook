# CanNet portfolio programme

Handbook chapter 19. Ten hands-on projects, each fixing one of CanNet Bank's security pain points, built
in **your own public GitHub repository** so you can show the work on your CV, LinkedIn and in interviews.

## Start your portfolio repository

```bash
# 1. Copy the template into a new folder and make it your repository
git clone https://github.com/jomojay/cannet-devsecops-handbook
cp -r cannet-devsecops-handbook/portfolio/template my-cannet-portfolio
cd my-cannet-portfolio && git init -b main

# 2. Check your starting score (needs Python 3.11+ and PyYAML)
pip install pyyaml
python tools/check_progress.py

# 3. Publish it
gh repo create my-cannet-portfolio --public --source . --push
```

The included workflow `.github/workflows/progress.yml` re-scores the repository on every push and keeps the
progress table and badge in your README up to date.

## What is here

| File | Purpose |
| --- | --- |
| `projects.yaml` | What each project must contain to score 100% (deliverables, weights) |
| `check_progress.py` | Scores a portfolio repository against `projects.yaml` |
| `template/` | Starter repository: README with progress table, one folder per project with a README template, the checker and the workflow |

## The projects

| ID | Project | CanNet pain point fixed |
| --- | --- | --- |
| PP-01 | Map the bank: architecture and threat model | No shared picture of the attack surface |
| PP-02 | Lock the main branch: rulesets and branch policy | Anyone could push to main or skip the pipeline |
| PP-03 | Build the secure pipeline | Secrets, vulnerable libraries and bad IaC reached production |
| PP-04 | Run the vulnerability management hub | Findings scattered; no SLAs or ownership |
| PP-05 | Deploy a secure landing zone | Flat network, public data, partial WAF |
| PP-06 | Remove the secrets: identity, OIDC and Key Vault | Standing admin rights and long-lived secrets |
| PP-07 | Only signed images run | Any image could run next to the card platform |
| PP-08 | Penetration test a bank API | Broken object level authorisation in partner APIs |
| PP-09 | Detect and respond | Short, partial logs; regulator clocks missed |
| PP-10 | Secure the AI assistant | Customer data sent to a public AI; prompt injection |

## Rules

- Test only what you own, or deliberately vulnerable lab applications.
- Never commit real secrets, tokens, subscription IDs, tenant IDs or personal data; redact screenshots.
- Delete cloud resources when a project is finished.
