# PP-06 Remove the secrets: identity, OIDC and Key Vault

> Part of my CanNet Bank security portfolio, based on the *DevSecOps, SSDLC and AppSec Handbook* by Jamiu Shomoye. CanNet Bank is fictional; all data here is synthetic.

## Problem

TODO: In your own words, the CanNet problem this solves. Start from: CanNet pipelines held long-lived cloud secrets, apps kept connection strings in settings, and administrators had standing rights. Each was one leak away from a breach.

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

- [ ] `evidence/oidc-run.png`: Pipeline run authenticated by OIDC
- [ ] `evidence/no-client-secret.png`: App registration with no secrets
- [ ] `evidence/managed-identity-read.png`: App reading Key Vault through managed identity
- [ ] `leak-drill.md`: Secret-leak drill write-up
- [ ] `pim-design.md`: Privileged access design
- [ ] `README.md`: Project write-up
