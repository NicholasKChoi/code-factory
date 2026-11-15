# ENG-016 acceptance-test 1

Verdict: PASS. Tip 6c43d70 on eng-016-checkout-sh-prefix-git-errors. No test files added by me; no commit made.

The implementer's `GitStderrTest` in `tests/acceptance/test_checkout.py` (plus the `noisy_git` helper)
already covers every criterion through the real script boundary. I reviewed it against the criteria,
ran it, and mutation-checked it.

## Coverage vs criteria
- C1 (drop_origin_refs both ends, exit 1, all stderr prefixed, no .tmp-*/target): `test_failure_in_the_clone_ref_steps_fails_the_command` (update-ref --stdin, for-each-ref delete, clone_into_tmp for-each-ref).
- C2 (git_q trap: subcommand, one `failed:` line, no `return 1`, raw line prefixed): `test_failed_git_q_names_the_git_call_in_one_failed_line` (clone, config code-factory.repo).
- C3 (table of audited reads): `test_failing_reads_print_only_prefixed_lines` (status, diff, ls-files tracked, ls-files others, cherry); convert rev-parse and merge-base/symbolic-ref have their own tests. `co` also checks every stderr line.
- C4 (probe control flow): merge-base probe test (nth 1, 2, all) and both symbolic-ref tests (task, fetch).
- C5: asserted in the ref-steps test (`tmp_left() == []`, target absent).
- C6: CHANGELOG entry present under Unreleased.

## Run
Full `commands.acceptance` ran: 241 tests, OK (1 expected failure, pre-existing). Lint (`commands.lint`) clean.

## Mutation checks (checkout.sh, each undone with `git checkout --`; `git diff --exit-code` clean afterwards)
All 16 killed on the assertion naming the behavior:
- on_err `return` mapping removed: `'clone' not found in 'checkout.sh: failed: return 1'`.
- drop_origin_refs update-ref end / for-each-ref end / clone_into_tmp for-each-ref made raw `git`: `unprefixed stderr line: 'RAWGIT boom'`.
- git_p returns 0 instead of rc: `0 != 1` (pipefail failure lost).
- is_dirty status, untracked diff, ls-files others, ls-files tracked, cherry made raw: unprefixed stderr line.
- merge-base probe 1 and 2 made raw: unprefixed stderr line.
- reconcile symbolic-ref `|| true` removed: `1 != 0` (no longer a detached head); reconcile_and_fetch and cmd_fetch symbolic-ref made raw: unprefixed line.
- convert rev-parse made raw: `'checkout.sh: RAWGIT boom' not found in ['RAWGIT boom', ...]`.

## Failures
None. Criteria not expressible: none.
