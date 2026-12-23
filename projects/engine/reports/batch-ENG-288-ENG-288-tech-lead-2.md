# Tech-lead report: batch ENG-288-ENG-288

Decision: no blockers, no untested hotspots. Opened the draft PR.

PR (bottom to top):
- https://github.com/NicholasKChoi/code-factory/pull/395, base `main`, new, head a14b5aa23765006b7a2a3c40d22c876e7bc4f44b

## Merge risk
**medium** - `scripts/serve.py` replaces a script that agents call from prompts (a public call surface); backward-compatible in behavior, and a revert restores the `.sh`.

## Review focus
- `scripts/serve.py:84-106` - `stop` signals the process group of the pid in the pid file; a leader-only signal would leave child servers holding the port - pinned by `test_serve.py`: test_stop_kills_the_whole_group_not_only_the_leader
- `scripts/serve.py:123-165` - the wait loop must treat an exited, unreaped child as dead and must not leave the server holding the caller's pipes - pinned by `test_serve.py`: test_command_that_exits_at_once_fails_within_the_wait and test_captured_pipes_close_while_the_server_keeps_running

## Reviewed
`origin/main...eng-288-port-serve`: 10 files, +550/-88 (serve.py +185, serve.sh deleted, model, tests, four prompt call lines).

## Notes
- Remaining `serve.sh` mentions are the model's `origin.path` (the old script is read from the archive), a no-`serve.sh` assertion in test_allow_coverage.py, and the frozen migration test's rule table. All are expected.
- No BACKLOG.md edit in the diff, so the model found no quirk.

## Verdict
verdict: OPENED
pr: ENG-288 395 a14b5aa23765006b7a2a3c40d22c876e7bc4f44b new
