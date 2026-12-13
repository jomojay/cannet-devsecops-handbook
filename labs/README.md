# CanNet DevSecOps labs

Handbook chapter 17. Run every lab on your own laptop or a sandbox subscription. Never point these
tools at CanNet systems or anything you do not own or have written permission to test.

> **Portfolio project kits.** The ten `pp-*` folders beside this file are the full lab kits for the
> portfolio projects PP-01 to PP-10 (handbook chapter 19): starter code, deliberately broken changes,
> reference solutions, tested tooling and real expected output. The short exercises below are a quick
> warm-up; the `pp-*` kits are the graded projects you showcase.

Prerequisites: Docker Desktop, Git, Python 3.12, Node.js 20+, VS Code, Burp Suite Professional
(Community works for most labs), a free GitHub account, a free SonarCloud organisation.

---

## Lab 1: Threat model a feature (chapter 04)
1. Install OWASP Threat Dragon (desktop) or use the web version.
2. Model "add a beneficiary" in CanNet Mobile: app, Front Door, Mobile BFF, core adapter, SMS provider.
3. Mark the internet and CDE trust boundaries.
4. Fill `threat-models/TEMPLATE.md`: at least 8 STRIDE threats, 3 rated High, each with a requirement.
5. **Done when:** AppSec reviewer agrees every High threat has a testable requirement.

## Lab 2: Break and fix (chapter 06)
```bash
cd secure-coding/python && pip install pytest && pytest -q
cd ../javascript && node --test
```
1. Read each vulnerable function and explain the attack in one sentence.
2. Write one new test that exploits the vulnerable version in a different way.
3. **Done when:** you can explain why each fixed version stops your new test.

## Lab 3: Build the secure pipeline (chapter 07)
1. Fork a small Python or Node sample app (for example your own `python-sample-vscode-flask-tutorial` fork).
2. Copy `pipelines/github-actions/cannet-secure-pipeline.yml` into `.github/workflows/` and keep the
   `secrets`, `sast`, `sca` and `iac` jobs. Add `SONAR_TOKEN` as a repository secret.
3. Make each gate fail on purpose: commit a fake AWS key, add `eval()` on user input, add an old
   vulnerable library, add a storage account with public access.
4. Fix each one and watch the run go green.
5. **Done when:** branch protection requires all four checks and a red check blocks merge.

## Lab 4: Secrets and supply chain (chapters 08, 09)
```bash
pip install pre-commit
cat > .pre-commit-config.yaml <<'YAML'
repos:
  - repo: https://github.com/gitleaks/gitleaks
    rev: v8.30.1
    hooks:
      - id: gitleaks
YAML
pre-commit install
# DependencyTrack
curl -LO https://dependencytrack.org/docker-compose.yml && docker compose up -d
```
1. Commit a fake key and watch the hook block it.
2. Generate an SBOM: `docker run --rm -v "$PWD:/src" anchore/syft /src -o cyclonedx-json > sbom.cdx.json`.
3. Upload it in the DependencyTrack UI (http://localhost:8080) and review the vulnerable components.
4. Create a local cosign key pair, sign a local registry image, and verify it.
5. **Done when:** you can show a blocked secret, an SBOM with findings, and a verified signature.

## Lab 5: IaC and policy (chapter 10)
```bash
cd iac/bicep && bicep build main.bicep --stdout > /tmp/main.json
pip install checkov && checkov -f /tmp/main.json --framework arm
```
1. Remove `.checkov.yaml` skips one at a time and decide for each: fix, or skip with a reason.
2. Write an Azure Policy from `policy/azure-policy/cannet-guardrails.json`, assign it in Audit in a
   sandbox subscription, and find the non-compliant resources.
3. **Done when:** your triage table matches the format in chapter 10.

## Lab 6: Harden Kubernetes (chapter 11)
```bash
kind create cluster --name cnb-lab
helm repo add kyverno https://kyverno.github.io/kyverno/ && helm install kyverno kyverno/kyverno -n kyverno --create-namespace
kubectl apply -f policy/kyverno/cannet-baseline.yaml
kubectl apply -f k8s/cardhub-baseline.yaml
kubectl -n cardhub run debug --image=nginx       # expect: rejected
```
1. Read each rejection and match it to a Kyverno rule.
2. Replace the placeholder public key with your Lab 4 cosign key and deploy a signed image.
3. **Done when:** only your signed, non-root image runs in the `cardhub` namespace.

## Lab 7: Web and API testing with Burp (chapters 13.1, 13.2)
```bash
docker run -d -p 3000:3000 bkimminich/juice-shop
# OWASP crAPI: follow https://github.com/OWASP/crAPI#docker-compose
```
1. Juice Shop: find an IDOR on baskets with Autorize, a stored XSS, and a business logic flaw.
2. crAPI: find BOLA on vehicle location, mass assignment on orders, and an SSRF.
3. Use Turbo Intruder to attempt a race condition on a coupon or order.
4. Write two findings in `pentest/report-template.md` format.
5. **Done when:** another tester can reproduce your findings from your report alone.

## Lab 8: Mobile testing (chapter 13.3)
1. Download the OWASP MAS crackmes (UnCrackable Level 1 and 2) from https://mas.owasp.org/crackmes/.
2. Run them on an Android emulator; bypass root detection with Frida; extract the secret.
3. Decompile with jadx and explain where the secret was and how you found it.
4. **Done when:** you can bypass the root check two different ways.

## Lab 9: Cloud-native attack paths (chapter 13.5)
1. Kubernetes Goat (https://github.com/madhuakula/kubernetes-goat) on your kind cluster: complete the
   scenarios on container escape, service account abuse and secrets in environment variables.
2. CI/CD Goat (https://github.com/cider-security-research/cicd-goat): complete the first three
   challenges on poisoned pipeline execution.
3. **Done when:** you can draw the attack path for one scenario and name the control that breaks it.

## Lab 10: Vulnerability life cycle (chapter 12)
```bash
git clone https://github.com/DefectDojo/django-DefectDojo && cd django-DefectDojo
docker compose build && docker compose up -d
docker compose logs initializer | grep "Admin password:"
```
1. Create an API v2 key; import a Trivy and a ZAP report with `scripts/defectdojo/import_scan.py`.
2. Triage: verify two findings, mark one false positive with a reason, risk-accept one.
3. Run the bridge in dry-run against a SolarWinds Service Desk trial or sandbox:
   `DRY_RUN=1 python scripts/defectdojo/dojo_to_solarwinds.py`.
4. Re-import a clean scan and confirm the fixed finding closes.
5. **Done when:** you can show the full trail from finding to closure.
