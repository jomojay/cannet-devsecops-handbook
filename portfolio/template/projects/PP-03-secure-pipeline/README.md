# PP-03 Build the secure pipeline

> Part of my CanNet Bank security portfolio, based on the *DevSecOps, SSDLC and AppSec Handbook* by Jamiu Shomoye. CanNet Bank is fictional; all data here is synthetic.

## Problem

TODO: In your own words, the CanNet problem this solves. Start from: Releases at CanNet were tested for function, not security. Secrets, vulnerable libraries and misconfigured infrastructure reached production because nothing stopped them.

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

- [ ] `.github/workflows/*.yml`: Your pipeline (copied into the portfolio repository)
- [ ] `sonar-project.properties`: Your Sonar configuration
- [ ] `evidence/red-*.png`: Failing gates (at least 3)
- [ ] `evidence/green-pr.png`: The fixed, passing pull request
- [ ] `sbom.cdx.json`: An SBOM from your pipeline
- [ ] `control-map.md`: Your pipeline control map
- [ ] `README.md`: Project write-up
