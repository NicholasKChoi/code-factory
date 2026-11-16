# ENG-049 spec gate 3

Verdict: READY

Re-spec 2 closes the three review-1 findings in Scope and criteria. I read origin/main.

- Stale head: the current head is `headRefOid` from `gh pr view`. A logged GREEN counts only at that SHA when it equals the recorded head. The assumption is listed under Unverified assumptions.
- Unclosed `needs-you:` lines: the fixed `needs-you: #<n> not auto-merged: <reason>` form is never open. The existing open rule in manage.md (around line 959) covers only stale-body lines, so the carve-out is consistent with it.
- `babysit` false: `ci-wait.sh` runs only when `babysit` is true. The Mode: `babysit` sentence and the `templates/REPO.md` comment stay unchanged and true.

Other checks:
- Tests: no acceptance test reads manage.md prose.
- Invariants and Risk `high`: both match the previous gate.
- Docs sweep: `templates/` and the CI-watching statements are now included.
- On merge `none` and no open questions: valid.
- Size: prose only.

## Notes (non-blocking)

- The babysit GREEN log line (names the PR and the SHA) is in Scope but has no criterion of its own. Review should check that the line names both. Suggested criterion: the babysit exit-0 run-log line names the PR and a SHA.
- The Rework 1 "Keep" item quotes the exact `timeout 300 ... ci-wait.sh` command. The Scope says only "a limit manage.md states". Either is fine, as long as the limit is stated and the Bash timeout matches.
- Step 3 (the babysit skip) is listed after step 2 but must be applied before it. The implementer should order it first in manage.md.
