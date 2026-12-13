#!/usr/bin/env bash
# PP-05 step 4: create the CanNet guardrail definitions, group them in one initiative, assign it to a resource group.
# Usage:  RG=rg-cnb-lab-spoke LOCATIONS='["westeurope","northeurope","global"]' ./tools/create_guardrails.sh          # dry run
#         RG=rg-cnb-lab-spoke APPLY=1 ./tools/create_guardrails.sh                                                   # apply
# Needs: az (logged in, Owner or Resource Policy Contributor on the subscription), jq.
# Skips cnb-pci-deny-spoke-peering: it needs the hub VNet ID and only makes sense at the PCI management group.
set -euo pipefail
RG="${RG:?set RG to the resource group to protect}"
LOCATIONS="${LOCATIONS:-[\"westeurope\",\"northeurope\",\"global\"]}"
SRC="${SRC:-$(cd "$(dirname "$0")/../../.." && pwd)/policy/azure-policy/cannet-guardrails.json}"
SET=cnb-lab-guardrails
run() { if [[ "${APPLY:-0}" == "1" ]]; then "$@"; else printf 'DRY RUN  %q' "$1"; shift; printf ' %q' "$@"; echo; fi; }
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
sub=$( [[ "${APPLY:-0}" == "1" ]] && az account show --query id -o tsv || echo "<subscription-id>")

refs="[]"
for name in $(jq -r '.definitions | keys[]' "$SRC"); do
  [[ "$name" == "cnb-pci-deny-spoke-peering" ]] && continue
  jq ".definitions[\"$name\"].policyRule" "$SRC" > "$tmp/$name.rules.json"
  jq ".definitions[\"$name\"].parameters" "$SRC" > "$tmp/$name.params.json"
  run az policy definition create --name "$name" \
      --display-name "$(jq -r ".definitions[\"$name\"].displayName" "$SRC")" \
      --mode "$(jq -r ".definitions[\"$name\"].mode" "$SRC")" \
      --rules "$tmp/$name.rules.json" --params "$tmp/$name.params.json" -o none
  if [[ "$name" == "cnb-allowed-locations" ]]; then
    ref=$(jq -n --arg id "/subscriptions/$sub/providers/Microsoft.Authorization/policyDefinitions/$name" \
      '{policyDefinitionId:$id, parameters:{allowedLocations:{value:"[parameters('"'"'allowedLocations'"'"')]"}}}')
  else
    ref=$(jq -n --arg id "/subscriptions/$sub/providers/Microsoft.Authorization/policyDefinitions/$name" '{policyDefinitionId:$id}')
  fi
  refs=$(jq --argjson r "$ref" '. + [$r]' <<<"$refs")
done
echo "$refs" > "$tmp/set.json"
echo '{"allowedLocations":{"type":"Array"}}' > "$tmp/set.params.json"
run az policy set-definition create --name "$SET" --display-name "CanNet lab guardrails (PP-05)" \
    --definitions "$tmp/set.json" --params "$tmp/set.params.json" -o none
run az policy assignment create --name "$SET" --display-name "CanNet lab guardrails" \
    --policy-set-definition "$SET" --scope "/subscriptions/$sub/resourceGroups/$RG" \
    --params "{\"allowedLocations\":{\"value\":$LOCATIONS}}" -o none
echo "Initiative $SET with $(jq length <<<"$refs") definitions -> resource group $RG"
[[ "${APPLY:-0}" == "1" ]] || echo "Dry run only. Re-run with APPLY=1 to create."
