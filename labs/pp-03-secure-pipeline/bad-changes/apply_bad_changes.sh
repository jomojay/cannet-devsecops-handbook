#!/usr/bin/env bash
# PP-03 step 6: copy the deliberately insecure changes into your cardhub-api repository.
# Run from the root of your cardhub-api repository, on a new branch:
#   git switch -c feature/settlement-report
#   bash /path/to/labs/pp-03-secure-pipeline/bad-changes/apply_bad_changes.sh
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
cp "$HERE/app/processor_client.py" app/processor_client.py
cp "$HERE/deploy/terraform/exports.tf" deploy/terraform/exports.tf
cat "$HERE/requirements-addition.txt" >> requirements.txt
echo "Added: app/processor_client.py, deploy/terraform/exports.tf, PyYAML==5.3 in requirements.txt"
echo "Next: git add -A && git commit -m 'Add settlement report export' && git push -u origin HEAD"
