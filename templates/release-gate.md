# Release gate checklist (G5): <application> <version>

Handbook chapter 03. Signed by the release manager; attached to the change record.

- [ ] G1 to G4 records linked (requirements, threat model, pipeline run, DAST/pentest)
- [ ] No open Critical or High findings without an approved risk exception (DefectDojo link)
- [ ] Image deployed by digest; digest signed with the CanNet release key
- [ ] SBOM uploaded to DependencyTrack for this version
- [ ] New security events emitted and Sentinel rules live for new abuse cases
- [ ] Secrets in Key Vault; no new secrets in configuration
- [ ] Rollback plan tested in staging
- [ ] For T0: CAB approval with CISO delegate; for PCI scope: change impact on CDE assessed (PCI 6.5.2)

| Role | Name | Date |
| --- | --- | --- |
| Release manager | | |
| Tech lead | | |
| AppSec (T0 and T1) | | |
