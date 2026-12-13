# PP-07 lab kit: Only signed images run

Companion to handbook project PP-07 (chapter 19).

| Path | What it holds |
| --- | --- |
| `starter/Dockerfile` | CardHub's image as built: `latest` base, root user, extra tools, a secret in `ENV` |
| `solution/Dockerfile` | Hardened: multi-stage, distroless runtime, user 65532, no shell, exec-form health check |
| `.github/workflows/build-sign.yml` | Build, push to GitHub Container Registry, Trivy gate, keyless cosign signature by digest |
| `policies/` | Kyverno policies: registry allow-list, pod hardening, and keyless signature verification |
| `test/resources/` | Four pods used to test the policies: one good, one privileged, one root, one from Docker Hub |
| `expected-output/` | Real output of the checks below |

Verified on 13 December 2026: hadolint 2.14.0 (starter: 6 findings, solution: 0); Checkov 3.4.14 Dockerfile checks
(starter: 3 failed; solution: 36 passed, 0 failed); Kyverno CLI 1.16.1 applying the registry and hardening policies to the
four test pods (the three bad pods fail, the good one passes); all YAML parses. Not run here: the image build (this
workspace cannot pull base images), the workflow, and `verify-images.yaml`, which needs a registry and Sigstore online.
