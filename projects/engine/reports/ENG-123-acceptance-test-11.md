# ENG-123 acceptance-test 11

Verdict: PASS. No tests written, no commit. Tip tested: cbfe2ff.

Harness: configured (`tests/acceptance`, unittest on `fixture.py`). `acceptanceSetup` is empty.

## Coverage judgement
The diff already adds `tests/acceptance/test_rebase.py` (implementer-written) and edits `test_allow_coverage.py`. I read both against the ticket's criteria:
- Clean stack, printed tips equal pushed tips, and only own commits above the new parent.
- Squash-merge, with the lowest base naming either `A` or `main`.
- Patch-identical commit kept once.
- Conflict: children below it pushed, conflict branch and children above it unpushed, unprocessed list named.
- Base mismatch, 9 rows: wrong base, no PR, old tip not an ancestor, no own commits, unlisted PR on a lower child, unlisted PR on the top child, stale old tip below the fork point, old tip not on the new parent, old tip equal to the new parent tip. Each row asserts `origin` refs are unchanged and the cause line.
- Sibling PR on the parent is accepted.
- Verify failure.
- Non-lease push rejection.
- Lease rejection.
- Scratch removed on 7 exits.
- Usage errors with no `gh` call and no checkout.
- `allow.sh`: the rule is absent from the base group and present under `--with-prs`.

Nothing observable through the script boundary is left uncovered, so I wrote no further tests. The manage.md, agents, and docs criteria are "checked by reading" and are not testable (CLAUDE.md bans wording tests).

## Run
`python3 -m unittest discover -s tests/acceptance` in the task checkout: 568 tests, OK (238 s), including all `test_rebase.py`, `test_allow_coverage.py`, and `test_push.py` cases. The harness ran.

## Mutation checks
None were run, because I wrote no tests. The implementer's spec file was not re-mutated here; its latest commit (ec47fc8, "Order rebase.sh assertions so each catches its own break") records the implementer's own mutation pass. I did not verify it.

## Failures
None.

## Not expressible
- Prose criteria (manage.md Rebases, agents, docs, and the cited exit codes), by reading only.
- Rework 1 text fixes (header outcome-line order, agents/rebase.md wording): wording, so not tested.
