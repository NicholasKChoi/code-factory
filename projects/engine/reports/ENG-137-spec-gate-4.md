# ENG-137 spec gate (4)

**Verdict: READY**

ticket-lint: no errors or warnings. Base read at origin/main.

Both gaps from gate 2 are closed: Scope now covers every `ci-wait.sh` start in Mode `babysit` (first wait, restart after PENDING/RERAN/FIXED, restart after an update push), with 124 ending babysitting for the pass, and the bound is named (script default 300 s, Bash timeout 6 minutes, matching open-PR step 3).

Checked at origin/main (`commands/manage.md`):
- The quoted prose exists: Mode `drive` "without blocking on it", Mode `babysit` "Wait with a background shell command" and the `# run_in_background` block, "then start `ci-wait.sh` again", "restart babysitting from that push".
- `checks-evidence.sh` exit contract (0, 124, other) matches its header; default bound 300.
- No open ticket overlaps (TASK-GRAPH has no other babysit/manage.md work). Risk `standard` is right (prose, no criticalPaths).
- Item 17: the drive-pass exception to the background wait is listed by place; no other agent/pipeline/reference/doc statement of the babysit wait (grep found `ci-wait.sh` only in `commands/manage.md` and `docs/guide.md`'s script list).
- Item 12 and 15 not applicable.

## Notes (non-blocking)

- Two statements the implementer will hit in the search: Auto-merge conditions (~line 1356, "`ci-wait.sh` exited 0 on its current head") and Head pin (~1392, "before its first `ci-wait.sh` call"). In a drive pass the babysit GREEN now comes from `checks-evidence.sh` exit 0 (which may rest on a logged GREEN). Reword to "the babysit CI wait exited 0" or equivalent so Auto-merge does not contradict the drive-pass path.
- `checks-evidence.sh` polls at a fixed 30 s, so the babysit interval ("default 60s") does not apply in a drive pass; say so in the babysit prose.
- Exit 1 of `checks-evidence.sh` includes "no current head (gh pr view failed)"; sending it to the babysitter is acceptable.
