# ENG-231 spec-gate report 2

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-231-next-py-chat-design-wait.md`. Read at `origin/main`. The ticket has no Depends-on.

ticket-lint: exit 0, no errors. Its warnings were sibling-overlap on `docs/guide.md` (ENG-223 to ENG-228) and on `scripts/next.sh` (ENG-224), one review-only criterion, and the non-empty Open questions.

- The `docs/guide.md` overlaps are fine to run in parallel: it is a REPO.md `hubFiles` entry. ENG-224 names `next.sh` only as "searched and left unchanged". No sibling rewrites code this ticket rewrites.
- The review-only criterion (line 91) covers prose in `commands/manage.md`, `docs/guide.md`, and a docstring. That is text no test can run, so reviewer confirmation is allowed.

## Checks that pass

- **Grounded scope**: the code matches the ticket's account of it.
  - `scripts/next.sh` embedded rule 1 is a `blocked` assignment keyed on `waiting` and board states, as the ticket says.
  - `scripts/declines.py` line 2 says "Imported by merge.sh decline and next.sh".
  - `board.py list` prints `id, kind, state, blocks, question`, so the `blocks` cell the rule keys on exists.
  - `commands/manage.md` has the drive-table `design` terminal and Mode `next` rule 1.
  - `docs/guide.md` has the `designQuestions: chat` paragraph and the `pick: wait` sentence at about line 489.
- **Callers**: every caller found by search runs `next.sh` as a command line, so the wrapper keeps them working.
  - `test_merge_message.py:313-320` writes its own fake `next.sh`, so the port does not touch it.
  - `allow.sh:64` and `test_allow_coverage.py` stay true.
- **Existing tests**: the only test files that run `next.sh` for its behavior are `test_next.py` and `test_drive_loop.py`. Both go through the wrapper and stay unchanged. No test sets `designQuestions: chat`, as the ticket says.
- **Stale docs**: no doc other than those in Scope (including the searched-and-unchanged list) says rule 1 resumes a milestone on an empty `waiting` list.
- **Exception clause (item 17)**: the new "chat-mode drive pass is blocked" exception is covered. The ticket edits manage.md Mode `next` rule 1, the drive terminal sentence, and guide.md, and moves the decision into the tested `next.py`. No other statement of the rule turned up.
- **Risk `high`**: `next.sh` is not in `criticalPaths`. It is plausible as high because the ticket rewrites an ordered decision table that every drive pass reads. I left it unchanged.
- **Untested hotspots**: each one has a failing test.
  - The new rule's five conditions: criteria 1 to 3.
  - Rule order and the `then:` pick: the parity tests plus a per-rule mutation in criterion 4.
  - The wrapper's exit code and stdout passthrough: `test_next.py` runs through the wrapper.
  - The forced-pick and `wait` invariants: properties in criteria 5 and 6.
- **Input validation**: the single `designQuestions` line is a hand read, which is under the 5-field threshold. PROJECT.md Decisions makes plugin scripts stdlib-only.
- **Unverified assumptions `none`**: right. The ticket relies on local files and `board.py`, which the tests run for real.

## Notes

- Q201 recommends B (seeded `random.Random`), and the criteria and Scope already read as B (mutation checks, runs in the sandbox). Once the owner confirms, drop the Open question and state the generator in Scope.

## Spec gaps

- Open questions / Scope (property tests) - the ticket's one Open question (board item Q201, still unanswered) decides how the property tests of criteria 5 and 6 are built, and Scope says "the generator library is the Open question". Option A (Hypothesis) needs work the ticket does not scope: a requirements file, a CI step, a REPO.md Tooling gaps entry (an `On merge` item), and skipping the tests locally. A skip contradicts the criteria's mutation checks, which only run when the tests run. An implementer would have to guess between A and B. Proposed fix: the owner answers Q201 (recommendation B, stdlib `random.Random` over a fixed seed list and example count, printing the failing state). Then the ticket deletes the Open question, states the choice in Scope, and, if A is chosen, adds the CI, requirements, and Tooling-gaps work plus `On merge` and drops the mutation-check claims. [owner]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=1 mechanical=0
