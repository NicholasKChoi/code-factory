# ENG-156 spec gate 2

Verdict: NEEDS_SPEC (one mechanical gap)

Checks run: `git fetch`, `code-repo.sh`, `ticket-lint.py --graph ... --spec <code repo> origin/main` (exit 0, no errors or warnings). Read `scripts/drive-cost.py`, `tests/acceptance/test_drive_cost.py`, `agents/retro.md`, and ENG-154 and design/M4.md "Log lines" at origin/main.

## Gaps

1. **Docs (item 11) - mechanical** - Scope updates the header's "Log lines read" and "Attribution" paragraphs only. The header's "Stdout, markdown" paragraph also becomes untrue and is not in Scope:
   - It says `logged` is "the sum of every `cost=` field". The ticket makes `logged` the sum of `agent:` lines' `cost=` and excludes the driver pass line's.
   - It says the `manager` row's runs are "sessions with a transcript" and the agent rows' runs are "agent transcripts". An agent session is now a run of `<agent>`, not of `manager`.
   - It says `unattributed` runs are "sessions or `session=None` passes". `agent:` lines with `session=None` now count too.
   - Attribution rule 6 ("the session transcript is `manager`") and rule 7 ("Manager and unattributed cost go to no ticket") are inside the Attribution paragraph. They are covered only if the implementer reads that paragraph as including both.
   - Fix: add the Stdout paragraph to the header edits in Scope, and add a criterion that no header sentence contradicts the final rules. The criterion states the rule, not replacement text.

## Notes (non-blocking)

- Scope does not say whether agent sessions count toward the `sessions` line. This is implied, since `sessions` is the record count. A test row would pin it.
- Scope does not say what happens when one session id appears on two `agent:` lines with different `<agent>` or `<id>` values, or on both an `agent:` line and a pass line. Scope says the agent attribution wins in the second case, but the costs of both lines still sum into the session's logged cost. State a rule (for example, the first `agent:` line names it, and costs sum) or declare the case out of scope. This is an edge case, not the main path.
- Checks that passed:
  - The line form matches design Contracts and ENG-154 Scope 4. The `model=` field is unused here, which is fine.
  - The existing test fixture has no `agent:` or `driver` line. Its `issue:` line with `session=` must stay ignored, and the ticket says so.
  - No other doc or test depends on the change. `agents/retro.md`'s "manager share" stays true.
  - Risk `standard` is right: `drive-cost.py` is not a criticalPath.
  - There is no overlap with ENG-154, which writes the lines.
  - Unverified assumptions `none` is right. No external service is called.
  - No criterion quotes a code name or pins a stale number.
