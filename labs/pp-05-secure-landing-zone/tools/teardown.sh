#!/usr/bin/env bash
# PP-05 step 8: delete everything the lab created. Run it the same day you deploy.
# Usage: RGS="rg-cnb-lab-weu rg-cnb-lab-spoke" ./tools/teardown.sh
set -euo pipefail
RGS="${RGS:?list the resource groups to delete}"
for rg in $RGS; do
  az policy assignment delete --name cnb-lab-guardrails --scope "$(az group show -n "$rg" --query id -o tsv)" 2>/dev/null || true
  echo "Deleting $rg (takes 10 to 20 minutes; the firewall goes last)"
  az group delete -n "$rg" --yes
done
az group list --query "[?starts_with(name,'rg-cnb-lab')].name" -o tsv | grep . && echo "Still present: check again later" || echo "All lab resource groups deleted"
