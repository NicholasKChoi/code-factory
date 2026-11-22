# ENG-131 spec gate (report 2)

Verdict: NEEDS_SPEC

ticket-lint at origin/main: no errors, no warnings.

## Gaps

1. Item 16, untested hotspot (Scope item 3, criterion "commands/manage.md states, once ...").
   - Missing: Risk is `high`. The place where a defect does the most damage is the manager's checkpoint placement and the exit-3 action. Both live only in `commands/manage.md` prose. If a checkpoint lands between the agents of a Batch gate, or between the push and the auto-merge/Rebases run-through, the pass ends after an action a revert does not undo (a push or a merge). If exit 3 does not stop every later launch, the cap does nothing.
   - The only criterion for this is "review checks every statement ... agrees". That is a reviewer reading prose, not a test that fails when the logic breaks. tech-lead returns NEEDS_SPEC for it.
   - An implementer would guess where the units begin and end. The prose has no test, and CLAUDE.md forbids wording tests.
   - Proposed fix: move the decision into code that a test covers.
     - Option A: give `pass-context.sh` a second subcommand, or make `check` take a unit name. The unit-name set (gate launch group, batch gate start, milestone stage, ticket-stage group, scanner group, debug, babysitter, rebases start) is a fixed table in the script. An unknown or between-agents name (for example `batch-gate-mid`) exits 2. The prose then only passes the unit name. A test covers each name and the rejected ones.
     - Option B: narrow the ticket to a few checkpoints where an early end is safe. State for each why a revert is not needed. Put the review focus in the ticket.
     - Either way, the "launch nothing more and keep row statuses" behavior should be reduced to the exit code the script returns, which is already tested.
   - A criterion that a test can fail on must replace the review-only one. The prose-agreement review can stay as a note.

## Checked and fine

- Scope names exist at origin/main:
  - Existing: `scripts/allow.sh`, `scripts/discovery.sh` (exemplar), `tests/acceptance/test_lock.py`, `tests/acceptance/fixture.py` (`REMOVED_VARS` exists, lacks the two vars), `test_allow_coverage.py` (prefix check as stated), manage.md drive-pass paragraph (line ~179), Terminal conditions, Final summary, Rebases, and the guide `LOOP` row (`lock.sh`, `next.sh`).
  - New, and the ticket says so: `scripts/pass-context.sh`, `tests/acceptance/test_pass_context.py`.
- C3 cases, precedence, samples, marker path and the `cap:` / `ended ... context cap` wording match design/M3.md C3 and the Behavior rules rows.
- Existing tests: none of `test_checkout.py` `InstallDocsTest`, `test_checks_evidence.py`, `test_merge_message.py`, `test_simplify_proof.py` or `test_upgrade_plan.py` pins the whole rule set or a count. `test_allow_without_merge_flags_adds_no_gh_rules` asserts "merge.sh" and "gh pr" are absent from the output, and the new rule names contain neither.
- The only other statement of how a drive pass ends is manage.md Terminal conditions, as the ticket says. `docs/guide.md` line ~428 does not list terminal conditions.
- Invariants, Unverified assumptions, On merge `none`, Diagram, Risk `high`, Docs (upgrade, init, guide, CHANGELOG) and the overlap listing with ENG-123, ENG-128, ENG-129 and ENG-130 are acceptable.
- No schema-library need: the input is two env vars and one argument.

## Notes

- A rule for `drive-cost.py`, which does not exist yet, is inert, as the ticket says. Make sure `stale_entries` in `test_allow_coverage.py` is unaffected (it should be: it only covers `EXEMPT`).
