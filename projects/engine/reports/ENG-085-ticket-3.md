# ENG-085 ticket re-spec (report 3)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-085-checkout-bound-fetch-https-fallback.md
ticket-lint: clean (exit 0).

## Summary

ENG-085 "Bound checkout.sh's origin fetch and retry it over HTTPS", Bug, component scripts, standalone, Risk standard, ~50 LOC, Depends on none. Re-spec 1 folds in all three gaps of spec-gate report 2 and the notes that change implementer work. Read at origin/main: `scripts/checkout.sh` (header exit codes, `die`, `fetch_origin`, `set_clone_config`, `cmd_fetch`, dispatch), `scripts/push.sh` (`attempt`, `https_form`, timeout validation), `tests/acceptance/test_push.py` (shims, `test_hanging_transport_is_killed_and_retried`), `tests/acceptance/test_checkout.py` (`git_wrapper`, `fail_git`, stale-warning tests).

## Changes

- Gap 1: bad `CODE_FACTORY_FETCH_TIMEOUT` (same rule as push.sh, whole seconds >= 1) exits 2 via `die`, checked only by `task`, `scratch`, `fetch`, before any fetch or clone; `remove`, `clean`, `convert` ignore it. Header's exit-2 entry gains the case. Criterion asserts code, prefix, no fetch logged, no checkout/.tmp dir, and that `remove` is unaffected. Exact message text left to the implementer (not fixed by design).
- Gap 2: took the gate's alternative: BatchMode dropped (moved to Out of scope); script sets `GIT_TERMINAL_PROMPT=0` and must not set `GIT_SSH_COMMAND`/`core.sshCommand`. New criterion: shim records the env per attempt; a user-set `GIT_SSH_COMMAND` fake ssh is observed to run.
- Gap 3: each attempt `timeout --kill-after=5 <limit>`; double-hang test asserts elapsed >= 2 x limit and < 2 x (limit + 5) + stated slack, for task, scratch, and fetch.
- Notes folded: non-retry criterion is a table (exit 1 via `fail_git`, plus one other status); stale-warning criterion is a rule over every such existing test, with two examples named; sourced-helper option must check `tests/acceptance/fixture.py` and script-copying tests; docs grep note (only CHANGELOG mentions `CODE_FACTORY_PUSH_TIMEOUT`); "Rules agree across agents" added to Invariants as conditional on a `references/` change. Unverified assumptions gained the insteadOf-on-fetch and timeout-signals-ssh items.

## Diagrams

None (single component, not a control loop).

## Open questions

none

## Overlap

None found; no branch work exists for this ticket (graph row `needs_spec`, no branch).
