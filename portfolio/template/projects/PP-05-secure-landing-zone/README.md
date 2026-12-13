# PP-05 Deploy a secure landing zone

> Part of my CanNet Bank security portfolio, based on the *DevSecOps, SSDLC and AppSec Handbook* by Jamiu Shomoye. CanNet Bank is fictional; all data here is synthetic.

## Problem

TODO: In your own words, the CanNet problem this solves. Start from: As built, CanNet ran everything in one flat network with public databases and a WAF on only one app. One compromised app could reach the card platform.

## What I built

TODO: What you built, the tools and versions, and the key design decisions.

## Architecture

TODO: Embed your diagram, for example `![Architecture](diagrams/your-diagram.png)`.

## Evidence

TODO: Embed or link each screenshot and file from the deliverables table, one line each saying what it proves.

## Results

TODO: Before and after, with at least one number (findings blocked, CVEs removed, time to detect).

## What I learned

TODO: Two or three honest lessons, including one thing that failed first.

## How to reproduce

TODO: The commands someone else would run to repeat this.

## Deliverables checklist

- [ ] `iac/*`: Your Bicep or Terraform with any changes
- [ ] `evidence/checkov-clean.txt`: Checkov output with zero failures
- [ ] `evidence/policy-deny-*.png`: At least two policy denials
- [ ] `evidence/budget-alert.png`: Budget alert configured
- [ ] `diagrams/landing-zone.png`: Your deployed network
- [ ] `README.md`: Project write-up including cost and teardown
