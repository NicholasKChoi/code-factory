# ENG-284 ticket report 3 (re-spec 1)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-284-port-rebase.md`

## Summary

"Port rebase.sh to rebase.py" (component scripts, M7, Feature, Risk high). The LOC estimate is still 420, one unit: a single replay-and-push state machine. It depends on ENG-264, 266, 268, 273, 281, and 283. This re-spec folds in the five gaps from `reports/ENG-284-spec-gate-2.md`:

- **Unexpected git status and exception paths (untagged gap).** I re-read `rebase.sh` at origin/main (the `ancestor` and `rev` helpers, the `rev-list --count` stop, and the `trap`/`on_exit` path) and found the real cause. Scope item 2 had grouped `rev-parse` with the calls whose unexpected status must fail. At the base, the `rev` helper (`rev-parse -q --verify`) reads any failure as "no such commit", and each call site gives a fixed outcome: exit 4 for the old tip, the `--expect` tip, and a child's origin ref; exit 1 for `origin/<parent>` and for `HEAD` after the rebase. Scope now says the port keeps those outcomes.
  - Only `merge-base --is-ancestor` and `rev-list --count` treat a status outside 0/1 as a failure. Each now has a model row (both impls) and a criterion whose test fails if the port reads the status as "not an ancestor" (exit 4) or as zero own commits.
  - The exception path has no `sh` counterpart, so it is a `py`-only `test_rebase.py` case: exit 1, no traceback, scratch removed, `action: needs-you` last. That case is now in Scope item 4 and has its own criterion.
- **Callee names in model rows ([mechanical]).** Model rows that name a callee (`checkout` scratch, `graph` list, the `push` fallback, the `cleanup:` remove line) now match that name with a regex that accepts both the `.sh` and the `.py` form. Scope item 2 also records that ENG-273, 281, and 283 already make the base `rebase.sh` print the `.py` forms. The callee-name criterion now holds for the `py` impl through `test_rebase.py`.
- **Repo-wide "no file names rebase.sh" search.** The criterion now covers only the Scope item 3 sites (review-checked text) plus the `.sh` deletion. Code is covered by `test_allow_coverage.py` and by `test_rebases.py` with its stub renamed.
- **`rebase.py` not marked as new ([mechanical]).** Both mentions in items 3 and 4 now say "the new file of item 2". The path errors are gone.
- **SIGINT ([mechanical]).** The signal criterion is now a two-row case (SIGINT, SIGTERM) with the same outcome, and model item 1 has one input per signal.

Changed criteria are tagged `(respec 1)`, and `## Re-spec 1 - 2026-12-22` is appended.

Searches:
- `git grep rebase.sh origin/main` over `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `templates/`, `README.md`, `scripts/`, `bot/`, `hooks/`, `tests/`, and `.github/` finds the same 13 files Scope items 3 to 5 already list. Nothing new.
- `test_rebases.py` already feeds both the `rebase.sh:` and the `rebase.py:` head-record forms, so that criterion is met by an existing case.

## Diagrams

The existing state diagram stays: this ticket changes a core control loop and state machine. The new paths end at the Exit1 → Cleanup edges it already has.

## Lint

`ticket-lint.py --graph ... --spec` exits 0 with no errors. Warnings left standing:
- `loc` 420 > 400: the estimate gives the one-unit reason, and spec-gate item 6 accepted it.
- `sibling-overlap` on the hub and prompt files (`commands/upgrade.md`, `commands/manage.md`, `test_allow_coverage.py`, `README.md`, `commands/init.md`, `references/manage/prs.md`, `docs/guide.md`, `agents/tech-lead.md`): each is a one-word `.sh`→`.py` edit in a call line or list. The design's port rule (M7 Behavior rules, "two PRs touch ... `manage.md`": mechanical conflicts, no `dependsOn`) and REPO.md `hubFiles` cover these. Spec-gate 2 accepted them.
- `sibling-overlap` with ENG-285 on `scripts/rebase.sh`: ENG-285's Scope says it leaves `rebase.sh` unchanged.
- `sibling-overlap` with ENG-279 and ENG-285 on `scripts/rebases.py`: each edits a different script's name in the module docstring. These are text-only conflicts the rebase agent resolves. This re-spec added neither overlap, so no Depends on was added.

## Open questions

none

## Overlap

None beyond the sibling-overlap notes above.

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-284-port-rebase.md
risk: high
questions: 0
