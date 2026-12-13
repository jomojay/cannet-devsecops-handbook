#!/usr/bin/env bash
# Azure DevOps (Azure Repos) branch policies for the default branch of one repository.
# Usage: ORG_URL=https://dev.azure.com/cannet PROJECT=CardHub REPO=cardhub-api \
#        BUILD_DEF_ID=42 DEVSECOPS_GROUP_ID=<descriptor-or-id> MIN_REVIEWERS=2 ./set_branch_policies.sh
# Needs: az CLI with the azure-devops extension, a user or service principal with
# "Edit policies" on the repository. Policies are blocking unless stated.
set -euo pipefail
: "${ORG_URL:?}" "${PROJECT:?}" "${REPO:?}" "${BUILD_DEF_ID:?}" "${DEVSECOPS_GROUP_ID:?}"
BRANCH="${BRANCH:-main}"
az devops configure --defaults organization="$ORG_URL" project="$PROJECT"
repo_id=$(az repos show -r "$REPO" --query id -o tsv)
common=(--repository-id "$repo_id" --branch "$BRANCH" --blocking true --enabled true)

# 1. At least N reviewers; the author's vote does not count; votes reset on every new push
az repos policy approver-count create "${common[@]}" \
  --minimum-approver-count "${MIN_REVIEWERS:-2}" --creator-vote-counts false \
  --allow-downvotes false --reset-on-source-push true

# 2. Every comment resolved before completion
az repos policy comment-required create "${common[@]}"

# 3. Linked work item (change traceability for audit)
az repos policy work-item-linking create "${common[@]}"

# 4. Squash merge only (one reviewed commit per change on main)
az repos policy merge-strategy create "${common[@]}" --allow-squash true \
  --allow-no-fast-forward false --allow-rebase false --allow-rebase-merge false

# 5. Build validation: the security pipeline must pass on the PR, and goes stale after 12 hours
az repos policy build create "${common[@]}" --build-definition-id "$BUILD_DEF_ID" \
  --display-name "cannet-security-gate" --manual-queue-only false \
  --queue-on-source-update-only false --valid-duration 720

# 6. DevSecOps must approve changes to pipelines and security config
az repos policy required-reviewer create "${common[@]}" --required-reviewer-ids "$DEVSECOPS_GROUP_ID" \
  --path-filter "/azure-pipelines*.yml;/pipelines/*;/.checkov.yaml;/.gitleaks.toml;/sonar-project.properties" \
  --message "Pipeline or security configuration change: DevSecOps approval required"

az repos policy list --repository-id "$repo_id" --branch "$BRANCH" \
  --query "[].{type:type.displayName,blocking:isBlocking,enabled:isEnabled}" -o table
