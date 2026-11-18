# ENG-085 spec gate (report 4)

**Verdict: READY**

Read at origin/main: scripts/checkout.sh (fetch_origin line 274; callers in cmd_task, clone_into_tmp, cmd_fetch, convert line 892; header exit codes), scripts/push.sh (attempt, https_form), tests/acceptance/test_push.py (shims, ssh fakes), test_checkout.py (git_wrapper, fail_git, noisy_git, log_git), REPO.md criticalPaths, INVARIANTS.md, TASK-GRAPH.md, and spec-gate report 2.

All three gaps from report 2 are closed: bad-value exit 2 via `die` for task/scratch/fetch only, GIT_TERMINAL_PROMPT=0 with no BatchMode and no override of GIT_SSH_COMMAND, and a measurable elapsed-time window with `--kill-after=5` per attempt.

Checks: scope names exist; criteria are observable and carry no stale numbers; no open questions; invariants listed; Risk `standard` is right (`fetch_origin` is not a criticalPaths symbol); On merge `none`; docs grep claim holds (only CHANGELOG.md mentions CODE_FACTORY_PUSH_TIMEOUT); no overlap with open graph tickets; unverified assumptions cover the happy path (insteadOf, credential helper, timeout killing ssh). Existing tests use local-path origins (exit 128 or 1 from git), so they get no retry, and the Scope rule for existing tests covers the `timeout` wrapper.

## Notes (non-blocking)

- `convert` calls `fetch_origin` (checkout.sh line 892) but Scope says convert ignores the variable. Implementer should read that as: convert uses the default 30 and never validates, so a bad value in the environment does not turn convert's fetch into a `timeout` usage error (125). Worth one sentence in the header or ticket.
- The retry's `-c url.<https>.insteadOf=` is matched by the git shim as in test_push (`pushInsteadOf` there, `insteadOf` here); the shim's regex must match `\.insteadOf=` exactly, not just reuse the push one.
- The tests need an SSH-form `origin` on the code repo (`set-url`), since `set_clone_config` copies it into each clone.
