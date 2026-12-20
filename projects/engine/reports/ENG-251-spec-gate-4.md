# ENG-251 spec gate (round 4)

Read at `origin/main`. `scripts/state.py` is not on main yet; its contract was read from ENG-246 (a declared dependency), and the names match (`graph`, `update_checkpoint`, `StateError`, `mdtable.TableError`). The ENG-250 Scope for Recorded PR head was read too, and the ticket's edit of that paragraph's end state fits it.

Lint: no errors. The sibling-overlap warnings are on shared hub files (`commands/manage.md`, `docs/guide.md`, `test_allow_coverage.py`, `test_load_budget.py`). They fall in different sections, and ENG-257 and ENG-258 depend on this ticket. The two review-only and code-search warnings (criteria 6 and 7) are on prose and header-comment wording, which no test can run, so they are acceptable.

## Checks passed

- The round-2 gaps are closed. The Recorded PR head site is in Scope and Depends on has ENG-250. `--caller behind` is tied to the fork form. A `pr` cell that is not a bare number counts as no PR. The bare-number rule matches `babysit-start.sh`, which uses `^[1-9][0-9]*$`.
- Grounding: `stop()`, `cleanup`, `trap 'exit 1' INT TERM`, and the fork-form validation exist as described. `test_rebase.py` has `RebaseCase`, `RebaseTest`, and `ForkTest`. The `rebase.sh *` allow rule exists in `scripts/allow.sh`.
- Doc search: no further stale statement. `agents/rebase.md` (opening paragraph and the bookkeeping bullet), `docs/guide.md` (PR and rebase rows), `commands/upgrade.md`, and `commands/init.md` do not state that the manager records pushed tips or routes exits. `manage.md` lines 1817 and 1888 are covered by Scope.
- Existing tests: only `test_rebase.py` and `test_allow_coverage.py` mention `rebase.sh`. Neither depends on the changed behavior, because the existing cases run without `--caller`.
- Risk `high` is right (force-push script, checkpoint write). Each hotspot has a failing test named: the head write after the push, a partial push, a write failure leaving the exit code and `action:` unchanged, byte-identical output without `--caller`, and `action:` after `cleanup:` and on a signal. The exception is the behind-caller exit 4 route (gap 1).
- Input validation: the new `--caller` input is a single enum, so no schema library is needed.

## Notes

- The EXIT trap is installed after argument validation today. The `action: needs-you` line on usage errors after `--caller` parses needs an earlier trap. Criterion 2 tests this, so it is not a gap.
- If ENG-250 drops the "(Rebases: each tip ...)" parenthetical, ENG-251's edit of it should still land. ENG-251 depends on ENG-250, so it reads that end state.

## Spec gaps

- Scope, mapping table and manage.md exit-routing table, `behind` caller exit 4 - the table sends exit 4 for every caller to `action: rebase-agent whole-stack`. Today the base-behind caller sends exit 4 to Needs you with a `failed` `behind:` result and launches the rebase agent only on exit 3 and in the merge form. In the fork form exit 4 is what the script returns for a PR not reading DIRTY or BEHIND, a graph row not `in_review` (the `awaiting_merge` refusal manage.md Reconcile relies on), and a tip that is not the expected one. Launching the rebase agent for those would rebase a PR the script just refused, and the fork form passes no old tip, so the "whole-stack launch with the arguments the existing text gives" has no defined arguments. An implementer must guess between following the table (a changed, unsafe behavior) and keeping Needs you (contradicting the design table). - Decide the behind-caller exit 4 line: either `needs-you` (a design table row change: `4 | behind | action: needs-you`, with a test row), keeping today's Needs you handling and `failed` result, or state the launch arguments and the `behind:` result for it. [owner]
- Scope, `commands/manage.md` Rebases exit table - for the reconcile caller, exit 0 prints `action: bookkeeping`, which the ticket defines as "the rebase agent for Bookkeeping only". The reconcile caller is also "a direct caller of the babysitting step" (its Cases list, left untouched), and the Babysitting step stays. An action table keyed by the line reads as ending the caller's flow at the bookkeeping launch, so an implementer can drop the babysit call. - State in the `bookkeeping` row that the Babysitting step still follows for the callers that make its call (the reconcile caller; not the Auto-merge caller), as the base text's exit 0 bullet does. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 2 owner=1 mechanical=1
