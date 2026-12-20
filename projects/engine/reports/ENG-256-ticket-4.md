# ENG-256 ticket (4): re-spec 2

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-256-manage-callers-call-merge-qualify-open.md

## Summary

"Make Batch gate step 5, babysit, Open-PR pass, and Final summary call merge.sh qualify and merge.sh open" (component commands, M6). Size: 0 business-logic lines (prose edits to four `commands/manage.md` passages, net shrink of at least 4,000 bytes), plus test cases in `tests/acceptance/test_automerge.py`. Depends on ENG-252 and ENG-257. There are 13 criteria. They cover the qualify calls per caller, removing the restated rules, keeping the checks-evidence calls, `merge.sh open` in Final summary, the new Batch step 5 checks call, `reconcile.py run` after each merge, three Review-focus criteria (respec 2), the cited labels, the byte target, the same-decisions rule with its exceptions, and invariants.

## Findings folded in (spec-gate-3)

1. Type: changed from Chore to Feature. Scope and Context now say the Batch step 5 checks call is new behavior. The old "Chore: no decision changes" criterion is rewritten (respec 2): the same inputs give the same merges and declines, except where the new step 5 checks call or the `qualify` contract differs, and the report names those cases.
2. Risk, the owner-tagged gap: the manager decided `strongModelTriggers` apply, so Risk is now `high`. A new Scope block, "Decisions the prose hands to tested code", lists the three Review-focus decisions, and each has a (respec 2) criterion:
   - **Pin hand-off.** A new chain case in `test_automerge.py` runs three scripts with `gh` stubbed: `checks-evidence.sh` (live head differs from the recorded head), then `qualify` with `open-pr`, then `merge.sh run`. It asserts that `--match-head-commit` equals the judged live head. ENG-252's Pin cases must also pass unedited.
   - **Checks from a real call.** A row of the chain case gives `qualify` a `checks-evidence.sh` exit 124 line. It expects exit 3 `checks-pending` and no `gh pr merge` call. ENG-252's usage-error cases must also pass unedited: `none` while `requireChecks` is true, or an exit form while it is false, exits 2.
   - **Reconcile after a merge.** ENG-257's merge cases in `test_reconcile.py` must pass unedited: the row turns `integrated` once, a rerun is a no-op, and `rebase-above` prints only for PRs above the merged one.
   Limit: the step where the manager copies the pin from one call to the next is still prose. The tests cover the script contracts and the order the prose calls them in, not the prose itself. Moving the hand-off into code entirely, for example a `qualify` that also merges, would change ENG-252's design contract, so it was not done.
3. Out of scope [mechanical]: "`run` step 0" is now "`run` step 0 except the one sentence Scope names", and the duplicate Open-PR steps 1 to 2 item is gone. Scope now says ENG-257's Scope replaces that sentence, so this ticket edits it only if the integrated text still says it.

Also: Unverified assumptions now lists `gh pr merge --match-head-commit` refusing a merge when the head has moved, since the chain test stubs it. A sibling-overlap note was added to Scope.

## Lint

`ticket-lint.py --graph --spec` prints no errors. Warnings left standing:
- **17 `sibling-overlap` warnings** against ENG-247, 248, 249, 253, 254 and 255:
  - `commands/manage.md` is a REPO.md `hubFiles` entry, and the passages are disjoint, as Scope's note says.
  - `scripts/stale-body.sh`, `scripts/declines.py`, `test_load_budget.py` and `test_allow_coverage.py` are only named as context or as tests that must pass. This ticket edits none of them.
  - The only test file edited, `test_automerge.py`, belongs to ENG-252, which this ticket already depends on.
- **`review-only` on the same-decisions criterion:** it compares the decisions manager prose yields, which no test can run, so it stays review-checked with the implementer's report. Its high-risk parts (pin, checks, reconcile) have the tested criteria above.

Self-check items 1 to 17 are not run: the ticket is `high`, so spec-gate runs them.

## Diagrams

A component flowchart, updated so that the checks-evidence call feeds the caller and the `merge.sh run` exit 0 leads to `reconcile.py run`.

## Open questions

none

## Overlap

There is no throwaway-work overlap. This ticket adds a test case to ENG-252's `test_automerge.py`, which is covered by Depends on ENG-252.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-256-manage-callers-call-merge-qualify-open.md
risk: high
questions: 0
