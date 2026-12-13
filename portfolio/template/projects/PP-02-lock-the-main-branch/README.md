# PP-02 Lock the main branch: rulesets and branch policy

> Part of my CanNet Bank security portfolio, based on the *DevSecOps, SSDLC and AppSec Handbook* by Jamiu Shomoye. CanNet Bank is fictional; all data here is synthetic.

## Problem

TODO: In your own words, the CanNet problem this solves. Start from: As built, CanNet had no branch policy (weakness 10). A stolen developer token could push straight to main, and any team could edit its own pipeline to skip the scans.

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

- [ ] `rulesets/*.json`: The rulesets you applied
- [ ] `CODEOWNERS`: Your CODEOWNERS file
- [ ] `evidence/bypass-*.png`: One screenshot per rejected bypass attempt (at least 4)
- [ ] `evidence/branch-protection-evidence.csv`: Drift check output
- [ ] `README.md`: Project write-up with the bypass table filled in
