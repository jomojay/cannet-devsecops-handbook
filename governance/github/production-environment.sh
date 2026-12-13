#!/usr/bin/env bash
# Configure the "production" deployment environment in one repository:
# required reviewers (the release managers team), no self-review, a wait timer for T0,
# and deployments allowed only from protected branches (the ruleset-protected main).
# Usage: ORG=cannet-bank REPO=cardhub-api REVIEW_TEAM=release-managers WAIT_MIN=15 ./production-environment.sh
set -euo pipefail
team_id=$(gh api "orgs/$ORG/teams/$REVIEW_TEAM" --jq .id)
jq -n --argjson t "$team_id" --argjson w "${WAIT_MIN:-0}" '{
  wait_timer: $w,
  prevent_self_review: true,
  reviewers: [{type: "Team", id: $t}],
  deployment_branch_policy: {protected_branches: true, custom_branch_policies: false}
}' | gh api -X PUT "repos/$ORG/$REPO/environments/production" --input - --jq '"production: \(.protection_rules | length) protection rules"'
