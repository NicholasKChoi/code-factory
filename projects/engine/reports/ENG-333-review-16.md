# ENG-333 review 16 (delta, Re-spec 3)

Delta mode: reviewed `e60c851f..bb95bf0d` (one commit, `tests/acceptance/test_drive_end_sweep.py` +17 lines, no production change). Earlier state (25a78830, and e60c851 from simplify) stands as passed. Scratch: `review-eng-333-drive-notices-digest` at bb95bf0d.

## Blocking findings

None.

## Acceptance criteria

- (respec 3) cap and interrupted drives with a held pause entry post at once on a clock that never flushes: **pass**. `DigestUrgentTest.test_a_cap_or_interrupted_end_posts_in_its_own_sweep_and_drops_its_held_pause_entry` (test_drive_end_sweep.py:944) has two rows. Each writes a pending file with a pause entry for the log (`first == last == T0`), then runs one digest sweep with `times=[T0]`. The clock stays at T0, so `due()` (bot/run.py:535-536) is never true. The test asserts one message with the base heading (:956) and an empty pending `logs` (:957). I traced both by reading:
  - With `cap` or `interrupted` removed from `urgent()` (bot/run.py:545-546), the End goes to `digest.add` and the flush is not due, so the message list is `[]` and :956 fails.
  - With `digest.drop(path)` (bot/run.py:693) removed, nothing re-saves the file, so the entry stays and :957 fails.
  - The interrupted row's log is 200 s old with no lock, so it is past `OLD_SECONDS` and newer than `started` (now - 400).
  - The record shows a realistic-alternative break for each class (implementer 15, the rows for S:944, S:949, S:956).
- Every other criterion: passed in earlier reviews. The delta touches no production code and no earlier test.
- No INVARIANTS.md regressions: holds. "No owner answer is lost" (`bot/**`) is untouched: the delta has no production change, and the test writes only scratch boards and state.

## Mutation record

- `mutation-items.py check --skip-hash` ran over implementer reports 7, 9, 10 and 15, with `--skip-item` for :812, :816 and :817 (`DigestRepostTest`, named as its own by acceptance-test report 12). It exited 0 with no output.
- `--skip-hash` was passed because acceptance-test report 12 exists. The listing's hash `7867807f23ef096c` still matches report 15's `at` line.
- Claim rows for S:944 cover each claim in the name: a cap end posts in its own sweep (S:956), an interrupted end posts in its own sweep (S:956), and it drops its held pause entry (S:957). Each failing line is the assertion that checks its claim.
- Report 15 re-broke every row from :812 down against the current `bot/run.py`, so no break was run against code that changed after it was recorded.
- The deleted precondition (it read back the test's own write) was correctly removed.

## Tests against the Bar (branch-wide test diff)

- `git diff e60c851f..HEAD` on test paths only adds `DigestUrgentTest`. No earlier test was deleted or weakened.
- The new test is a two-row table with `subTest`, the same style as its siblings (`DigestFileTest` at :935). It edits no pre-existing test.

## Linter

`commands.lint` at the tip: py_compile OK, test_allow_coverage 20 OK, test_load_budget 9 OK, migration-check clean.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section does not apply.

## Non-blocking notes

- Both subTest rows share one state dir. Row 2 overwrites the pending file, and it serves only its own board, so row 1's record entry cannot affect it. This is fine as written.

## Coverage

- Reviewed: the delta commit bb95bf0d and its test-file context (helpers `run_digest`, `held`, `pending_file`, and the driver clock), plus `bot/run.py` `urgent`, `due`, and the `drive_end_sweep` urgent/held branch.
- Not run: acceptance tests (review runs none). UI inspection does not apply, since the diff has no browser UI and `commands.preview` is empty.
- Review checklist: Every diff and Bot apply. The delta changes no REPO.md field, no Discord handler, and no board write.

## Verdict
verdict: APPROVE
tip: bb95bf0df0bf21fd3f6f0dd0cf16b5f2057d6350
