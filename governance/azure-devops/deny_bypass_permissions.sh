#!/usr/bin/env bash
# Remove every way around the branch policies in an Azure DevOps project.
# Denies, on all Git repositories in the project, for Contributors, Project Administrators and the
# project build service identity: bypass policies on PR completion, bypass policies on push,
# force push, and editing policies. Project Collection Administrators cannot be denied by design,
# so membership of that group is kept to the break-glass accounts and every use is alerted on (chapter 14).
#
# Usage: ORG_URL=https://dev.azure.com/cannet PROJECT=CardHub ./deny_bypass_permissions.sh
set -euo pipefail
: "${ORG_URL:?}" "${PROJECT:?}"
GIT_NS=2e9eb7ed-3c0a-47d4-87c1-0ffdd275fd87   # Git Repositories security namespace
# Bits in that namespace (az devops security permission namespace show --id $GIT_NS):
FORCE_PUSH=8; EDIT_POLICIES=2048; BYPASS_PUSH=32768; BYPASS_PR=16384
DENY=$((FORCE_PUSH + EDIT_POLICIES + BYPASS_PUSH + BYPASS_PR))

project_id=$(az devops project show -p "$PROJECT" --org "$ORG_URL" --query id -o tsv)
token="repoV2/$project_id"
for group in "Contributors" "Project Administrators"; do
  desc=$(az devops security group list --org "$ORG_URL" -p "$PROJECT" \
         --query "graphGroups[?displayName=='$group'].descriptor | [0]" -o tsv)
  az devops security permission update --org "$ORG_URL" --namespace-id "$GIT_NS" \
    --subject "$desc" --token "$token" --deny-bit "$DENY" --merge true -o none
  echo "denied bypass, force push and edit policies for $group"
done
build_svc=$(az devops user list --org "$ORG_URL" --top 1000 \
  --query "members[?contains(user.displayName,'$PROJECT Build Service')].user.descriptor | [0]" -o tsv)
if [[ -n "$build_svc" ]]; then
  az devops security permission update --org "$ORG_URL" --namespace-id "$GIT_NS" \
    --subject "$build_svc" --token "$token" --deny-bit "$DENY" --merge true -o none
  echo "denied for $PROJECT Build Service"
fi
