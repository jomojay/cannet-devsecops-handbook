# PP-07 Only signed images run: container trust chain

> Part of my CanNet Bank security portfolio, based on the *DevSecOps, SSDLC and AppSec Handbook* by Jamiu Shomoye. CanNet Bank is fictional; all data here is synthetic.

## Problem

TODO: In your own words, the CanNet problem this solves. Start from: Anyone who could push to CanNet's registry could run code next to the card platform. Images were not signed and the clusters admitted anything.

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

- [ ] `Dockerfile`: Hardened Dockerfile
- [ ] `evidence/trivy-before.json`: Scan before hardening
- [ ] `evidence/trivy-after.json`: Scan after hardening
- [ ] `policies/*.yaml`: Kyverno policies you applied
- [ ] `evidence/admission-*.png`: Allowed and denied admissions (at least 3)
- [ ] `diagrams/trust-chain.png`: Your trust chain diagram
- [ ] `README.md`: Project write-up
