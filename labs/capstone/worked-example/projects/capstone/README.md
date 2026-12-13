# Capstone: CanNet's security programme

> Worked example for the *DevSecOps, SSDLC and AppSec Handbook* by Jamiu Shomoye. CanNet Bank is fictional; all data is synthetic.

## Problem
CanNet was built with twelve weaknesses (chapter 05.1): any one could have turned a small breach into a bank-wide one, and nobody could see them together.

## What I built
Ten projects that close the twelve weaknesses, from a threat model to an AI guardrail, each with proof. This folder ties them together.

## Architecture
As built and hardened diagrams: [as-built](../PP-01-map-the-bank/diagrams/source/as-built.mmd), [hardened](../PP-01-map-the-bank/diagrams/source/hardened.mmd).

## Evidence
- Programme summary: [programme-summary.md](programme-summary.md)
- Control evidence: [control-evidence.csv](control-evidence.csv)
- Metrics: [metrics.md](metrics.md)
- Walkthrough recording: https://example.com/your-recording (replace with your own link)

## Results
Twelve of twelve weaknesses have a control and evidence; sixteen of twenty CanNet controls link to proof; five of five pentest findings retested closed.

## What I learned
Proof beats claims: every control here was attacked or tested before it was counted. The residual risks column is where the real conversation with a CISO starts.

## How to reproduce
Each project folder has its own README; the lab kits in the handbook's companion repository regenerate every evidence file.
