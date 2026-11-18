# ENG-085 implementer 7 (rework 1)

Branch eng-085-checkout-bound-fetch-https-fallback, tip 5c0431c3a62b51635a67fd101be115d5056b51ed (was 666dfe3), checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-085-checkout-bound-fetch-https-fallback.
`checkout.sh task` reused the checkout; tip unchanged, so no own-commit check was needed.

## Files touched
- tests/acceptance/test_checkout.py: FetchBoundTest only. Deleted `remove_flag()`, the no-op `.replace(...)` in `write_exec`, and the unused `call()` (deleted rather than wired in: its `fetch` branch builds a new target, which the hang test must not do). No change to scripts/checkout.sh.
- Ticket Rework 1 checklist ticked.

## Base-failure record (Bug)
Scratch checkout of base 1d2460b (`checkout.sh scratch regress-ENG-085 1d2460b`), branch's test_checkout.py copied in, run with
`python3 -m unittest discover -s tests/acceptance -p test_checkout.py -k test_hanging_transport_is_killed -k test_failed_ssh_attempt_retries`:
- test_hanging_transport_is_killed_and_retried_then_falls_back_to_stale_refs: `subprocess.TimeoutExpired` after 60 s for each of subTests task, scratch, fetch (`checkout.sh task ... hung-task origin/main` etc.).
- test_failed_ssh_attempt_retries_over_https_and_gets_fresh_refs: subTest `timeout`: `TimeoutExpired` after 60 s (task fresh-ssh-hang); subTest `exit 255`: `AssertionError: 'using the last-fetched refs' unexpectedly found` in stderr (the stale-warning assertion).
Scratch removed.

## Checks
- Lint (commands.lint steps run directly: bash -n, py_compile, shellcheck -S warning): rc 0, no output.
- commands.acceptance: 386 tests, OK.
- Mutation checks: none new; only dead helper code was deleted and no test logic changed.
- No new doc claims, no pinned outputs, no unverified assumptions added.

## Status
needs_review
