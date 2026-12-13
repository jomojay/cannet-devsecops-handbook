# Secret-leak drill: <date>

Handbook PP-06 step 6 and chapter 09 runbook. Times in UTC. Fill every line; "not done" is an honest answer.

## 1. Detection
- Secret type and where it was committed (repository, branch, file, commit SHA):
- How it was detected (tool, check name, link to the failed run):
- Detected at: <time>   Committed at: <time>   Exposure window: <minutes>

## 2. Contain: rotate and revoke FIRST
- New secret created in Key Vault at: <time> (new version ID, last 4 characters only)
- Apps confirmed using the new version at: <time> (how you checked)
- Old secret revoked or disabled at the issuer at: <time>
- Proof the old secret no longer works (command and result, no secret values):

## 3. Remove from history
- Branch rewritten with: `git reset --soft` / `git rebase -i` / git filter-repo (which, and why)
- Force pushed with `--force-with-lease` at: <time>   Reached main? yes / no
- gitleaks re-run on the branch: result

## 4. Record
- Ticket or incident ID:
- Who was told (owner, security), and when:
- Would this be reportable? (see chapter 14: what data could the secret reach?)

## 5. Lessons
- Why did it happen?
- Which control caught it, and which control could have stopped it earlier (pre-commit hook, IDE plug-in)?
