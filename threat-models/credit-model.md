# Threat model: CanNet credit scoring model (EU AI Act high-risk)

Handbook chapter 15. Combined security and model risk view; reviewed every model release.

| ID | Threat | Category | Mitigation |
| --- | --- | --- | --- |
| M1 | Training data poisoned through a compromised data pipeline | OWASP LLM04 / Art. 10, 15 | Versioned data assets, write access limited to the data platform team, lineage checks before training |
| M2 | Model artefact swapped in the registry | Supply chain / Art. 15 | Signed model artefacts, registry RBAC, deployment verifies signature |
| M3 | Applicants game features (for example inflating inflows before applying) | Robustness / Art. 15 | Feature stability windows, anomaly flags routed to human review |
| M4 | Unfair outcomes across sex, age or region | Fairness / Art. 10 | Fairlearn checks at release and monthly; thresholds in the model card |
| M5 | Officers rubber-stamp scores | Human oversight / Art. 14 | Reason codes shown, second review for declines, override rate monitored |
| M6 | Decisions cannot be explained or reconstructed | Record-keeping / Art. 12, GDPR Art. 22 | Every score logged with model version, input hash, output and officer decision |
| M7 | Model inversion or membership inference through repeated queries | Confidentiality | Scores visible only to authorised officers in Atlas; no external scoring API |
