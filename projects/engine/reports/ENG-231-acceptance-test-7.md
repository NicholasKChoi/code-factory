# ENG-231 acceptance-test 7

- Branch `eng-231-next-py-chat-design-wait`, tip `931a0961d43c04280e99ee545b44f097bb8907c5`, base `main`. Checkout: `worktrees/eng-231-next-py-chat-design-wait` (clean).
- `commands.acceptanceSetup` is empty. Each spec file ran through `run.sh` with `python3 -m unittest discover -s tests/acceptance -p <file>`. A direct `unittest <module>` call cannot import `fixture`, so I used discovery.

## Tests written

None. The diff already adds `tests/acceptance/test_next_chat.py`, `tests/acceptance/test_next_property.py`, and the `ci.yml` checks in `tests/acceptance/test_ci_shard.py`. They cover every ticket criterion that is observable through the `next.sh` / `next.py` boundary:

- drive pass with a chat-mode design stage, an open handoff, and a tagged chore gives `pick: run` / `forced: yes`.
- `pick: wait` with a why naming the milestone, step, and handoff, for all 5 stages.
- the 13 no-fire rows.
- the unknown `designQuestions` value exits 1 with an empty stdout.
- the wrapper and CI install-step checks.

I found nothing left uncovered, so I added no duplicate tests and committed nothing.

## Run results (all pass)

| File | Result |
|------|--------|
| `test_next.py` (parity, unedited) | 52 ran, OK |
| `test_next_chat.py` | 8 ran, OK |
| `test_ci_shard.py` | 8 ran, OK |
| `test_drive_loop.py` (calls `next.sh`) | 62 ran, OK |
| `test_allow_coverage.py` | 19 ran, OK |
| `test_load_budget.py` (manage.md size ratchet) | 4 ran, OK |
| `test_next_property.py` | 2 ran, both skipped (below) |

The harness ran. No failures.

## Skipped tests

- `test_forced_pick_runs_unless_an_earlier_rule_fires` and `test_wait_exactly_when_blocked_and_nothing_moves` in `test_next_property.py`.
  - Cause: `hypothesis` is not installed in the sandbox. The skip reason names the package and `tests/acceptance/requirements.txt`.
  - Under `CI=true` the same condition fails instead of skipping, so a broken install cannot pass CI silently. A chat test already runs that path.
  - The condition is stated and nothing in `commands.acceptanceSetup` or `commands.shellSetup` can provide it. `REPO.md` `## Tooling gaps` does not name it yet. The ticket's On merge adds that entry, and the caller said to note it. I treated it as non-blocking.
  - The property tests (criteria 5 and 6) remain unverified until the CI run on the PR head shows them passing.

## Mutation checks

No test, row, or assertion was added by me, so no break was made. No `mutate-` scratch was created, and the task checkout was never edited. `git status` of the task checkout was clean before and after. The implementer's and review's break records cover the existing specs. Review reported a per-rule break table over all 16 `RULES` rows and the 13 no-fire rows, each failing its own check.

## Criteria not expressible

Criteria 5 and 6 (the Hypothesis property runs) cannot run in this sandbox. They need the CI run.

## Verdict note

Sandbox runs show no failure. The only unverified item is the property tests.

## Verdict
verdict: PASS
tip: 931a0961d43c04280e99ee545b44f097bb8907c5
