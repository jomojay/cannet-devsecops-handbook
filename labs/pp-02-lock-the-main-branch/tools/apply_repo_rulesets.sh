#!/usr/bin/env bash
# Apply the PP-02 rulesets to ONE repository (works on GitHub Free for public repositories).
# Usage:  REPO=you/cardhub-api ./tools/apply_repo_rulesets.sh                 # dry run: prints what it would send
#         REPO=you/cardhub-api APPROVALS=0 ./tools/apply_repo_rulesets.sh    # solo learner, no reviewer
#         REPO=you/cardhub-api APPLY=1 ./tools/apply_repo_rulesets.sh        # creates or updates (by name)
#         ENFORCEMENT=evaluate ...                                           # report-only first (needs Team or Enterprise;
#                                                                            # on Free, use active)
# Needs: gh (logged in as the repository owner) and jq.
set -euo pipefail
REPO="${REPO:?set REPO=owner/name}"
APPROVALS="${APPROVALS:-1}"
ENFORCEMENT="${ENFORCEMENT:-active}"
DIR="$(cd "$(dirname "$0")/.." && pwd)"

render() {
  jq --argjson n "$APPROVALS" --arg e "$ENFORCEMENT" '
    .enforcement = $e
    | (.rules[]? | select(.type=="pull_request") | .parameters) |=
        (.required_approving_review_count = $n
         | if $n == 0 then .require_code_owner_review = false | .require_last_push_approval = false else . end)' "$1"
}

for f in "$DIR"/rulesets/*.json; do
  name=$(jq -r .name "$f")
  body=$(render "$f")
  id=$(gh api "repos/$REPO/rulesets" --jq ".[] | select(.name==\"$name\") | .id" 2>/dev/null || true)
  if [[ "${APPLY:-0}" != "1" ]]; then
    echo "DRY RUN  $name -> $REPO (existing id: ${id:-none}, enforcement: $ENFORCEMENT, approvals: $APPROVALS)"
    echo "$body" | jq -c '{target, rules: [.rules[].type]}'
    continue
  fi
  if [[ -n "$id" ]]; then
    echo "$body" | gh api -X PUT "repos/$REPO/rulesets/$id" --input - >/dev/null && echo "UPDATED  $name ($id)"
  else
    echo "$body" | gh api -X POST "repos/$REPO/rulesets" --input - --jq '"CREATED  \(.name) (\(.id))"'
  fi
done
