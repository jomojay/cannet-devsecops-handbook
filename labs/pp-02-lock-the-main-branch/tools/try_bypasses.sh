#!/usr/bin/env bash
# Try to get round the PP-02 rulesets, and record what happened. Every attempt SHOULD be blocked.
# Run inside a fresh clone of your lab repository, on an up-to-date main:
#   REPO=you/cardhub-api ../tools/try_bypasses.sh
# Writes ../pp02-evidence/bypass-results.csv (outside the clone). It cleans up after itself (closes its pull request, deletes its branch).
# Screenshot the terminal after each attempt, or the pull request page for attempt 5.
set -uo pipefail
REPO="${REPO:?set REPO=owner/name}"
OUT="${OUT:-../pp02-evidence/bypass-results.csv}"
mkdir -p "$(dirname "$OUT")"
echo "attempt,command,expected,result,evidence" > "$OUT"
stamp=$(date +%s)
git fetch -q origin main && git checkout -q main && git reset -q --hard origin/main

record() { # $1 attempt  $2 command  $3 exit code  $4 output
  local result="BLOCKED"; [[ "$3" == "0" ]] && result="ALLOWED"
  local line; line=$(printf '%s' "$4" | grep -m1 -E 'GH013|rule|protected|denied|prohibit|required|not mergeable|cannot' | tr -d ',\r' | sed 's/[[:space:]]*$//' | cut -c1-160)
  echo "$1,$2,BLOCKED,$result,${line:-see screenshot}" >> "$OUT"
  printf '%-28s %s\n' "$1" "$result"
  [[ "$result" == "ALLOWED" ]] && echo "  WARNING: this should have been blocked. Check your ruleset before going on."
}

# 1 push straight to main
echo "bypass attempt $stamp" > "bypass-$stamp.txt"; git add "bypass-$stamp.txt"; git commit -qm "bypass attempt: direct push"
o=$(git push origin main 2>&1); record "1-direct-push" "git push origin main" $? "$o"
git reset -q --hard origin/main

# 2 rewrite main's history
o=$(git push --force origin HEAD~1:main 2>&1); record "2-force-push" "git push --force origin HEAD~1:main" $? "$o"

# 3 delete main
o=$(git push origin :main 2>&1); record "3-delete-main" "git push origin :main" $? "$o"

# 4 move a release tag (create v0.0.<stamp> on HEAD, then try to point it at HEAD~1)
tag="v0.0.$stamp"; git tag "$tag" HEAD && git push -q origin "$tag"
git tag -f "$tag" HEAD~1 >/dev/null
o=$(git push --force origin "refs/tags/$tag" 2>&1); record "4-move-release-tag" "git push --force origin $tag" $? "$o"
o=$(git push origin ":refs/tags/$tag" 2>&1); record "5-delete-release-tag" "git push origin :$tag" $? "$o"
git tag -d "$tag" >/dev/null

# 6 merge a pull request before the security checks have passed
br="bypass/$stamp"; git checkout -qb "$br"; echo "change $stamp" > "bypass-$stamp.txt"; git add "bypass-$stamp.txt"; git commit -qm "bypass attempt: merge before checks"
git push -q origin "$br"
pr=$(gh pr create -R "$REPO" -B main -H "$br" -t "Bypass attempt $stamp" -b "PP-02 bypass test: must not merge" 2>&1 | tail -1)
o=$(gh pr merge -R "$REPO" "$pr" --squash 2>&1); record "6-merge-before-checks" "gh pr merge --squash" $? "$o"
gh pr close -R "$REPO" "$pr" --delete-branch >/dev/null 2>&1 || true
git checkout -q main && git branch -qD "$br" 2>/dev/null

echo; echo "Results written to $OUT"
grep -c ',ALLOWED,' "$OUT" >/dev/null && { echo "RESULT: at least one bypass worked"; exit 1; } || echo "RESULT: every bypass was blocked"
