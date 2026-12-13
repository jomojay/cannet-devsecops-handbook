#!/usr/bin/env bash
# PP-06 step 2: let ONE GitHub environment deploy to ONE resource group, with no secret anywhere.
# Creates an Entra app registration + service principal, adds a federated credential that trusts only
#   repo:<owner>/<repo>:environment:production
# and grants, on ONE resource group only: Contributor, plus Role Based Access Control Administrator limited by a
# condition to assigning the two Key Vault secret roles (the template assigns them; plain Contributor cannot). Prints the three IDs to store as GitHub VARIABLES (not secrets).
# Usage:  GH_REPO=you/cardhub-api RG=rg-cnb-lab-pp06 ./tools/setup_oidc.sh            # dry run
#         GH_REPO=you/cardhub-api RG=rg-cnb-lab-pp06 APPLY=1 ./tools/setup_oidc.sh    # apply
set -euo pipefail
GH_REPO="${GH_REPO:?set GH_REPO=owner/repo}"
RG="${RG:?set RG}"
ENVIRONMENT="${ENVIRONMENT:-production}"
NAME="${NAME:-gh-oidc-${GH_REPO//\//-}-$ENVIRONMENT}"
# Only these roles may be handed out by the pipeline: Key Vault Secrets User and Key Vault Secrets Officer.
CONDITION="((!(ActionMatches{'Microsoft.Authorization/roleAssignments/write'})) OR (@Request[Microsoft.Authorization/roleAssignments:RoleDefinitionId] ForAnyOfAnyValues:GuidEquals {4633458b-17de-408a-b874-0445c86b69e6, b86a8fe4-44ce-4948-aee5-eccb2c155cd7})) AND ((!(ActionMatches{'Microsoft.Authorization/roleAssignments/delete'})) OR (@Resource[Microsoft.Authorization/roleAssignments:RoleDefinitionId] ForAnyOfAnyValues:GuidEquals {4633458b-17de-408a-b874-0445c86b69e6, b86a8fe4-44ce-4948-aee5-eccb2c155cd7}))"
run() { if [[ "${APPLY:-0}" == "1" ]]; then "$@"; else printf 'DRY RUN '; printf ' %q' "$@"; echo; fi; }

cred=$(jq -n --arg s "repo:$GH_REPO:environment:$ENVIRONMENT" --arg n "$ENVIRONMENT" '{
  name: ("github-" + $n), issuer: "https://token.actions.githubusercontent.com",
  subject: $s, audiences: ["api://AzureADTokenExchange"],
  description: "GitHub Actions OIDC, one repository, one environment" }')

if [[ "${APPLY:-0}" == "1" ]]; then
  app_id=$(az ad app create --display-name "$NAME" --query appId -o tsv)
  az ad sp create --id "$app_id" -o none
  az ad app federated-credential create --id "$app_id" --parameters "$cred" -o none
  rg_id=$(az group show -n "$RG" --query id -o tsv)
  sleep 20   # the new service principal takes a moment to replicate before a role can be assigned
  az role assignment create --assignee "$app_id" --role Contributor --scope "$rg_id" -o none
  az role assignment create --assignee "$app_id" --role "Role Based Access Control Administrator" --scope "$rg_id" \
     --condition "$CONDITION" --condition-version 2.0 -o none
  echo "AZURE_CLIENT_ID=$app_id"
  echo "AZURE_TENANT_ID=$(az account show --query tenantId -o tsv)"
  echo "AZURE_SUBSCRIPTION_ID=$(az account show --query id -o tsv)"
  echo "Client secrets on the app: $(az ad app credential list --id "$app_id" --query 'length(@)' -o tsv) (must be 0)"
else
  run az ad app create --display-name "$NAME" --query appId -o tsv
  run az ad sp create --id '<appId>'
  echo "DRY RUN  az ad app federated-credential create --id <appId> --parameters"; echo "$cred" | jq .
  run az role assignment create --assignee '<appId>' --role Contributor --scope "/subscriptions/<sub>/resourceGroups/$RG"
  run az role assignment create --assignee '<appId>' --role "Role Based Access Control Administrator" \
      --scope "/subscriptions/<sub>/resourceGroups/$RG" --condition '<only Key Vault Secrets User or Officer>' --condition-version 2.0
  echo "Then store AZURE_CLIENT_ID, AZURE_TENANT_ID, AZURE_SUBSCRIPTION_ID as repository VARIABLES. No secret is created."
fi
