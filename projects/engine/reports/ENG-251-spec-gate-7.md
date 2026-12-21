# ENG-251 spec gate (round 7)

Read at `origin/main` (`scripts/rebase.sh`, `commands/manage.md`, `agents/rebase.md`). `state.py` comes from ENG-246, a declared dependency.

Lint: no errors. The sibling-overlap warnings (ENG-252) are on shared hub files in different sections. The review-only and code-search warnings (criteria 6 and 7) are on prose and header-comment wording, which no test can run. Both are acceptable, as in round 4.

## Checks passed

- Round-4 gap 2 is closed: the `bookkeeping` row keeps the Babysitting step for the reconcile caller. manage.md calls reconcile "a direct caller of the babysitting step".
- Round-4 gap 1 is answered by Q218 (B), and Scope now gives the launch arguments, the `behind:` result by outcome, and the sites to correct. The `failed` description at manage.md 1856-1860 and the "launches the rebase agent only on exit 3" statement are in Scope. The step 0.5 dedupe text stays true.
- Grounding: `stop`, the fork validation, the `trap cleanup EXIT` and `trap 'exit 1' INT TERM` pair, and the fork-form refusals (merge state, `in_review`, expected tip) are all in the base script. `usage` exits 2 before the traps, which Scope's "earlier trap" requirement covers.
- Docs: no stale site beyond those Scope names.
- Existing tests: only `test_rebase.py` and `test_allow_coverage.py` use `rebase.sh`. Existing cases run without `--caller`.
- Input validation: `--caller` is a single enum, so no schema library is needed.
- Hotspots with a failing test: the head write after the push, a partial push, a write failure leaving the exit code and `action:` unchanged, byte-identical output without `--caller`, `action:` after `cleanup:` and on a signal, and the `awaiting_merge` refusal printing the line with no push or write on the script side.

## Notes

- A fork-form exit 4 for "PR merge state is not DIRTY or BEHIND" (for example a PR that is already CLEAN) will now launch a sonnet agent each pass until the base moves, where it used to go to Needs you with no launch. A `failed` result dedupes it, so this costs one launch per base tip. The cost is acceptable, but the owner should know it.

## Spec gaps

- Scope, base-behind exit 4 and criterion 2 and 6, untested hotspot - Q218 turns a script refusal into an agent launch. The fork-form exit 4 covers a graph row that is not `in_review` (the `awaiting_merge` refusal reconcile relies on), a PR not DIRTY or BEHIND, and an expected tip that is not `origin/<branch>`. The only thing that stops the launched agent from rebasing and force-pushing that PR is prose in `agents/rebase.md` ("push nothing, report failed"). The agent also has a base-behind exit 3 case, which tells it to cascade one child onto `origin/<baseBranch>`, so a model can follow that case instead. The test rows cover only the script printing the line, and no test fails when the agent pushes. A force-push of an `awaiting_merge` PR is not undone by a revert, and tech-lead would list it under Review focus with no test behind it. An implementer cannot add a test for prose, so the guard would ship unverified. - Move the decision into the script, keeping Q218's launch for the cases where a rebase can help: print `action: needs-you` for the fork form's refusal causes (a row not `in_review`, a state not DIRTY or BEHIND, an expected tip that is not `origin/<branch>`), and `action: rebase-agent whole-stack` only for the other fork-form exit 4 causes. Add test rows that fail when a refusal cause prints the launch line. Or the owner states that Q218 (B) covers refusals too, and Scope then names a code-side guard the agent runs before any push (a script call with a tested exit) in place of the prose-only rule. [owner]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=1 mechanical=0
