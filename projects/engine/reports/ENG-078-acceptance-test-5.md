# ENG-078 acceptance-test 5

Verdict: PASS. Tip 65f76344cfe6bf0ebedb5e19ae51f18a085462fa. No new tests were needed and nothing was committed.

## Run
- The task checkout was clean at the start (the leftover break from report 4 is gone).
- `python3 -m unittest discover -s tests/acceptance`: 357 tests, OK. The harness ran.
- `tests/acceptance/test_pull_main.py` (18 tests, committed earlier) covers:
  - fast-forward, with the old and new tip named and no merge commit;
  - `current` leaves the checkout unchanged;
  - checkout path and factory dir both resolve to the main checkout;
  - untracked files do not block the pull;
  - an untracked file the commit would overwrite causes a skip and the file survives;
  - fetch failure;
  - a failing git guard (corrupt index) exits nonzero with no pull;
  - bad arguments exit 2;
  - 9 skip rows (other branch, detached, modified, staged, diverged, merge, rebase, cherry-pick, bisect), each asserting status word, reason, and unchanged snapshot.
- The allow coverage and header criteria are covered by the existing `test_allow_coverage.py` and `test_checks_evidence.py`, which pass.

## Mutation checks
All breaks were in `scripts/pull-main.sh`, undone by reverting the edit. `git diff --exit-code` was clean afterwards.
- Diverged guard replaced by `true` (the `merge-base --is-ancestor "$old" "$new"` line): `test_skips_diverged` failed on `'not fast-forwardable' not found`.
- Operation-in-progress skip in the marker loop replaced by `:`: `test_skips_merge`, `test_skips_rebase`, `test_skips_cherry_pick`, and `test_skips_bisect` failed on the status or reason assertion.
- Tracked-changes `git status` wrapped in `|| true`: `test_a_failing_git_guard_stops_the_script_without_pulling` failed (`0 unexpectedly found in (0, 2)`).
- Not mutation-checked: the other skip rows, wrong branch, detached, modified, staged, and the fetch rows.

## Not expressible in this harness
- The manage.md step 0.2 prose criterion and the CHANGELOG text. They are prose, and only the allow-coverage scan reaches them.
- `--no-auto-maintenance` on the fetch. It matters only in a read-only sandbox.
