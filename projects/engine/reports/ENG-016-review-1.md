# ENG-016 review 1

Verdict: REQUEST CHANGES
Branch: eng-016-checkout-sh-prefix-git-errors, tip 6bb2f975779dbd3c370616789f0f056ce243dba8. Base: origin/main.

## Blocking findings

1. tests/acceptance/test_checkout.py (GitStderrTest, the status, diff, ls-files `--others`, cherry, branch-listing and convert-rev-parse tests) - convention - Eight of the new tests end with the same four lines (`self.noisy_git(pattern)`, run the command, `assert_exit(done, 1)`, `assert_raw_prefixed(done)`). Criterion 3 asks for one table with one row per audited call. common.md (Tests) makes three or more blocks that repeat setup, instead of a table or helper, a blocking finding. The per-row repo state differs, but the tail does not. Direction: add one table over `(name, setup callable, pattern, command, expected exit)`, run each row in a `subTest`, and have each row's setup return its command. Put the shared tail in one helper (for example `assert_noisy_failure(pattern, run, code)`). Keep the probe tests (merge-base, symbolic-ref) and the git_q and drop-pair tables separate, since they assert control flow.

## Spec gaps
None.

## Acceptance criteria
- 1 (update-ref `--stdin` end and for-each-ref end fail, exit 1, all stderr prefixed): pass. `drop_origin_refs` uses `git_p` at both ends and pipefail fails the step. `test_failure_at_either_end_of_the_origin_ref_drop...` covers both ends. The `--stdin` pattern does not match the earlier `update-ref --no-deref HEAD HEAD`. The test also asserts no `.tmp-*` and no target dir.
- 2 (bare `git_q` failure): pass. `on_err` swaps the `return` BASH_COMMAND for `git $git_call`. `git_q` sets `git_call` without `-C <dir>`, and the handler exits, so exactly one `failed:` line prints. The table covers `clone` and `config code-factory.repo` and asserts the prefixed raw line, one `failed:` line, the subcommand, and no `return 1`. A handled `git_q ... || die` never reaches the trap, so it prints only its die message.
- 3 (one row per audited call, each failing at the base): code passes, test shape fails (finding 1). Every audited call in the Scope list is routed through `git_p`, and the diff leaves no unwrapped git call that prints raw stderr. The tests cover each call. I read the tests and did not run them (gate rule). By reading, each would see an unprefixed line at the base. Implementer mutation checks covered 7 of the 14 sites. The remaining ones (diff, both ls-files, convert rev-parse, first merge-base, reconcile symbolic-ref) are untested by mutation but follow the same one-token pattern.
- 4 (probes keep control flow): pass. The probes use `git_p`, which passes the exit status through, so `if`/`||` flow is unchanged. Tests cover merge-base nth 1, nth 2 and both, and the `symbolic-ref -q HEAD` reads treated as detached.
- 5 (no `.tmp-*` or target dir after a failing drop): pass, asserted in the drop-pair and branch-listing tests.
- 6 (CHANGELOG): pass.
- 7 (no INVARIANTS regressions): none of the INVARIANTS entries' Paths match `scripts/checkout.sh` or the tests except "Merging stays gated" (`scripts/**`); no `gh pr` call is added. The LESSONS fail-closed rule holds: no `|| true` was added, and the failing `rev-parse` in convert still ends in `die 1`.

## Linter
`bash -n`, `py_compile`, and `shellcheck -S warning scripts/checkout.sh` are clean (run by me).

## Review bot
`REPO.md` has no `reviewBot` block; skipped.

## Conventions and correctness checks
- Scripts checklist: each new `git_p` call runs in the same repo as the git call it replaces, so there is no cwd change. No destructive step lost fail-closed behavior: `wait $!` is kept for the diff, `|| die` is kept for status, ls-files and cherry, and pipefail covers both drop ends.
- `on_err` rewrites any `return ` BASH_COMMAND to `git $git_call`. Other unhandled `return 1` sites (`valid_branch`, `blocked_ancestor`, `branch_source`, `untracked_hit`, `remove_path`) would print a stale `git_call` if they ever ran unhandled. I checked every caller and all are inside `if`, `||` or `!` contexts, so none reaches the trap today. See note 2.
- Doc claims: the `on_err` comment ("a handled git_q never reaches the trap") holds, since ERR is suppressed under `||` and `if`. The CHANGELOG sentence is true for the listed `git_p` sites.

## Non-blocking notes
1. CHANGELOG.md: the new bullet has a blank line after it; the neighbouring Unreleased bullets are contiguous.
2. `on_err` keys on `cmd == "return *"`, so a future unhandled `return 1` from a non-git function would print a stale or empty `git_call`. Resetting `git_call=""` after a successful `git_q` and printing `return` when it is empty would harden this.
3. `untracked_hit`'s `[[ -z $(git_p ls-files -- ...) ]]` reads a failing ls-files as "untracked file present" (exit 4, not 1). It fails closed; the implementer flagged it as out of scope. Agreed.
4. `test_failing_ls_files_tracked_check_is_prefixed` asserts no exit code; criterion 3 allows this.
5. The implementer ran no regression check of the new tests at the base (Bug type); mutation reverts stood in for 7 of 14 sites.

## Coverage
Reviewed the whole diff: scripts/checkout.sh, tests/acceptance/test_checkout.py, CHANGELOG.md, and the implementer report. No UI. Ran only lint; no acceptance tests (gate rule). The scratch checkout `review-eng-016-checkout-sh-prefix-git-errors` is removed after this report.
