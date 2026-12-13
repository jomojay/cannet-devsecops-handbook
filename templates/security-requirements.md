# Security requirements: <epic name>

Handbook chapter 04. Attach to the epic before gate G1.

| Field | Value |
| --- | --- |
| Application and tier | e.g. P2 CardHub, T0 |
| Baseline | ASVS 5.0 Level 3 / Level 2 / Level 1; MASVS v2 groups if mobile |
| Data handled | Card data / personal data / national ID numbers / none |
| Product owner | |
| AppSec reviewer | |

## Requirements

| ID | Requirement (MUST / SHOULD) | Source | Verified by |
| --- | --- | --- | --- |
| CNB-AUTH-xx | | ASVS / MASVS / PCI / DORA / GDPR (or regional profile) | Unit test / integration test / pentest / code review |

## Abuse cases (at least three for T0 and T1)

| Actor | Goal | Abuse case | Requirement it creates |
| --- | --- | --- | --- |

## DPIA screening (two or more "yes" means a full DPIA before G2)

- [ ] Profiles customers or makes automated decisions about them
- [ ] Processes national ID numbers, biometrics, health or children's data
- [ ] Combines data sets in unexpected ways
- [ ] Sends personal data outside its home region (for example outside the EU)
- [ ] Systematically monitors people
- [ ] Uses AI on personal data
