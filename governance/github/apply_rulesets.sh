#!/usr/bin/env bash
# Apply CanNet organisation rulesets idempotently (create, or update by name).
# Usage: ORG=cannet-bank SECURITY_WORKFLOWS_REPO=security-workflows BREAK_GLASS_TEAM=devsecops-break-glass \
#        ./apply_rulesets.sh            # dry run: prints the payloads
#        APPLY=1 ./apply_rulesets.sh    # applies
# Needs: gh CLI authenticated as an organisation owner (or a GitHub App with organisation
# Administration: write), jq. Run it from the platform pipeline, not a laptop, so every change is logged.
set -euo pipefail
ORG="${ORG:?set ORG}"
WF_REPO="${SECURITY_WORKFLOWS_REPO:-security-workflows}"
BG_TEAM="${BREAK_GLASS_TEAM:-devsecops-break-glass}"
DIR="$(cd "$(dirname "$0")" && pwd)"

wf_repo_id=$(gh api "repos/$ORG/$WF_REPO" --jq .id)
bg_team_id=$(gh api "orgs/$ORG/teams/$BG_TEAM" --jq .id)

render() {
  jq --argjson wf "$wf_repo_id" --argjson bg "$bg_team_id" '
    (.rules[]? | select(.type=="workflows") | .parameters.workflows[].repository_id) |= $wf
    | (.bypass_actors[]? | select(.actor_type=="Team") | .actor_id) |= $bg' "$1"
}

for f in "$DIR"/org-ruleset-*.json; do
  name=$(jq -r .name "$f")
  body=$(render "$f")
  id=$(gh api "orgs/$ORG/rulesets" --paginate --jq ".[] | select(.name==\"$name\") | .id" || true)
  if [[ "${APPLY:-0}" != "1" ]]; then
    echo "== $name (existing id: ${id:-none})"; echo "$body" | jq -c .; continue
  fi
  if [[ -n "$id" ]]; then
    echo "$body" | gh api -X PUT "orgs/$ORG/rulesets/$id" --input - >/dev/null && echo "updated $name ($id)"
  else
    echo "$body" | gh api -X POST "orgs/$ORG/rulesets" --input - --jq '"created \(.name) (\(.id))"'
  fi
done
