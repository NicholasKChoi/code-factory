# ENG-039 acceptance-test 1

Verdict: PASS. Tip f3e0d777da987d0edce1eeda2dc5d478283a763c, no new commit (I wrote no tests; the implementer's cases cover the criteria).

## Run
`python3 -m unittest discover -s tests/acceptance` in the task checkout: 258 tests, OK (about 86 s). The harness ran.

## Cases reviewed (tests/acceptance/test_drive_loop.py, `test_stale_body_file_counts_as_change`, three subtests)
- create-only pass: logged changed=yes, then an unchanged pass logged changed=no (criterion 1, and the stop check of criterion 2). Passes.
- delete-only pass: same expectations, file absent afterwards (criterion 1). Passes.
- stale-body file present, pass leaves it alone: changed=no (criterion 2). Passes.
Each case first asserts the file's presence or absence as intended (the before/after check), so the data conditions are checked. The stub's `stale_body` step key is in the style of `changed`.

## Mutation checks
- Break: removed the `"$project"/reports/pr-*-stale-body-*.md` glob from `fingerprint()` in scripts/drive-loop.sh (this is the base behavior). Reran test_drive_loop.py: the create-only and delete-only subtests failed on test_drive_loop.py:164 (`['no'] != ['yes', 'no']`, the changed= assertion); the leave-alone subtest still passed, as expected since it guards the no-change path. Undone with `git checkout -- scripts/drive-loop.sh`; `git diff --exit-code` clean; drive-loop file rerun OK (3 tests).
- The leave-alone case was not mutation-checked separately; it pins that an untouched file does not force a change, which would fail only if the fingerprint included something volatile.

## Failures
None.

## Not expressible in this harness
Criteria 3 to 9 (manage.md and tech-lead.md prose rules: Fresh-session loop list, head-SHA comment, retry only on equal head, once-per-file head-moved line, resolved: marker, open rule) are prompt text with no executable boundary; left to review. CHANGELOG and invariant criteria are likewise not harness-testable.
