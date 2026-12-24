# ENG-322 review 9

- Branch `eng-322-next-py-answered-items`, tip `8ac0a2b358d64f903da0f6036dfe4885af6068ef`, base `origin/main`. Scratch `worktrees/review-eng-322-next-py-answered-items`, created at that tip and removed after this report.
- This is a re-review after rework 2. Review 7 bounced the task with one blocking finding about the Mutation checks record. The branch tip is the same as in review 7, and the task checkout is clean (`git status --short` prints nothing). No code or test changed, so the review 7 verdicts on code, tests, prose, lint, and invariants still hold. This pass checks only the record fix.

## Review 7 blocking finding 1: resolved

- `ENG-322-implementer-8.md` Mutation checks replaces the row `claim test_next_property.py:136 "gate status run"`.
  - The new break is `scripts/next.py:465` (`Rule("gate-status row", lambda s: s.ready, "run", ...`) with the pick changed to `"continue"`.
  - The new failing line is `test_next_property.py:142`, reported as `{'pick': 'continue', 'forced': 'yes'} != {'pick': 'run', 'forced': 'yes'}`.
- I checked this against the tip:
  - Line 465 is the gate-status rule.
  - Line 142 is `self.assertEqual({k: pick(m)[k] for k in ("pick", "forced")}, {"pick": "run", "forced": "yes"})`, which checks the pick the claim states.
  - The precondition holds: `m` has one `spec_ready` row, plain mode, and no earlier rule fires. So the break moves the pick from `run` to `continue`, and the recorded failure matches what the break must produce.
- The other claim rows for `:136` are unchanged from review 7, which found them correct ("answered item forces" fails 142, "otherwise unforced" fails 145).

## mutation-items.py check

I ran `mutation-items.py check <task checkout> origin/main ENG-322-implementer-4.md ENG-322-implementer-6.md ENG-322-implementer-8.md`. I passed no `--skip-hash` and no `--skip-item`, because the ticket has no acceptance-test report. The only output was `skipped tests/acceptance/models/drive-loop.json: unrecognized test file kind`. That file holds a state description and no assertions. No item problems were printed and no stale hash: report 8's record `at 8ac0a2b3... d14674ec302beb9e` is current.

## Acceptance criteria

1-8: pass, unchanged from review 7. The tip and tree are the same, and the evidence is given there per criterion.

## Invariants touched

- Rules agree across agents: holds (no change since review 7).
- Plugin paths stay portable: holds.
- Merging stays gated: holds.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

Notes 1-5 from review 7 are carried unchanged:
- the stale clause at `scripts/next.py:28-29`;
- long docstring lines;
- the double blank line at `test_drive_loop.py:258-259`;
- the `LeanLoopTest.board` name;
- the uncaptured background run in report 6.

## UI inspection

Not run: `commands.preview` is empty and the diff has no browser UI.

## Coverage

- I checked the replaced claim row against `scripts/next.py:465` and `tests/acceptance/test_next_property.py:134-146` at the tip.
- I ran the mutation-items check over all three implementer reports.
- I re-ran no lint, because no file changed since review 7. I ran no tests and no mutations.

## Verdict
verdict: APPROVE
tip: 8ac0a2b358d64f903da0f6036dfe4885af6068ef
