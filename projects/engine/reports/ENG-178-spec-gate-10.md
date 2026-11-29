# ENG-178 spec-gate report 10

ticket-lint: exit 0, no errors, one warning (review-only on the last criterion, line 96). The warning is on guide and header prose, which no test can run, so a reviewer-confirmed form is allowed. The criterion also names the guide statements it checks.

Code read at origin/main (`scripts/drive-loop.sh`, `bot/run.py` `take_request` and `request_source`, `scripts/control.py` `write_request`, `docs/guide.md`) and at the task checkout tip 8183806 for the branch-added text.

Re-spec 3 checks:
- Lean field: `write_request` at base writes only `at=` and `source=`, so "unchanged, full drive" holds. `take_request` at base starts with `--from-answer` alone, and `request_source` is the docstring the ticket says goes stale. All match.
- The header "Drive request" paragraph and the guide's "starts it again" and "resumes once" sentences are quoted from the branch tip 8183806, not from base. They exist there (header lines 68 and 139, guide lines 299 and 467). This agrees with the ticket's Branch work note.
- No-clobber lean create, precedence, and the failure line each have a test criterion that fails on the named mutation: a plain replace for the lean write, a full write that keeps the lean request, and a silent failure.
- Hotspots (item 16): lock-release-before-write order, the yield window, the status-read order, the lean downgrade, and the chain across bot and loop each have a test criterion.
- Risk high is right. No dependency. No exception clause against a repo-wide rule. `On merge: none` is correct. No open question. No new schema (a 3-field `key=value` file).

## Notes

- The no-clobber create needs a way to tell "path taken" from a real failure. A hard link that fails with the path present counts as success, and any other failure takes the stderr line. The implementer should test both.
- The `mv` shim in `test_drive_loop.py` does not see a hard link. Scope already says a test observing the write through a shim also observes the lean create, so the shim must cover `ln` too.

## Verdict
verdict: READY
