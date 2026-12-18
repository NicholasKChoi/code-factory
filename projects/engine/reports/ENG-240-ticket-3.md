# ENG-240 ticket report 3 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-240-mutation-record-check.md

## Summary

"Check the mutation record against mutation-items.sh before review sees it", component scripts, standalone (Milestone none), risk standard, about 140 LOC (up from 110). Depends on ENG-238, ENG-228, ENG-225, ENG-227, ENG-226, ENG-233, ENG-236, ENG-237, ENG-239. All are integrated except ENG-228, which is in_review. It adds `mutation-items.sh check [--skip-hash] <checkout> <base> <report>...`, and the implementer, the manager and review each call it. The criteria cover: a clean pass, a missing item row, a row naming two items, an item with only a claim row, whole-cell matching (line 1 against line 12), a token in another row's break cell, the empty/`none`/`gap` last-cell check (item rows only), the multi-report and newest-report rule (numeric `-9` against `-10`), a stale hash and `--skip-hash`, a missing section or `at` line, the unchanged listing mode and usage, the prose call sites, and `MANAGE_LIMIT`.

## Findings folded in

- **Row definition gap.** An item row is now a table line whose first cell, trimmed and with backticks stripped, equals the item `file:line` exactly. Tokens in other cells never count. A claim row is marked `claim <file:line>`, and `agents/implementer.md` and `agents/review.md` must name that marker. The empty/`none`/`gap` check covers item rows only. Each case in the gap's fix has its own `(respec 1)` criterion.
- **Same root cause, also fixed.** The old Scope checked only the newest implementer report. But `agents/review.md` at the base says a rework report holds only the rows it re-ran, and it reads rows from every implementer report. So `check` now takes every implementer report of the ticket. It reads rows from all of them, and reads the `at` hash only from the report with the highest `-<n>.md` number. The script picks that report, so no prose has to sort the reports. A missing section or `at` line is a problem only when the listing has items.
- **Type gap (Q206, owner answer A).** Type stays `Chore`, Milestone `none`. The template and `ticket-lint.py` reject a Feature with Milestone `none`, so I read "Feature-sized standalone" as a standalone Chore with Feature-sized scope. Scope's first paragraph now records the owner's decision to ship this new factory-internal gate behavior as a standalone Chore, and states that existing outputs (listing mode output and exit codes, pre-existing assertions) do not change. Launch Type Chore, written Type Chore. No open question remains.
- **Other updates.** The `commands/manage.md` headroom note now reads about 3.5 KB (176502 bytes against `MANAGE_LIMIT` 180000), since ENG-238 is integrated. `docs/guide.md` gets the "matches row for row" statement fixed. `scripts/verdict.py` is out of scope and keeps its own last-cell rule.

## Searches

I searched `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, the templates, `scripts/` and the tests at `origin/main` for `mutation-items`, `Mutation checks` and `claim row`. The prose sites are `agents/implementer.md`, `agents/review.md` and `docs/guide.md` (plus `agents/acceptance-test.md`, whose own record is out of scope). Two code sites are relevant: `scripts/allow.sh` (its `mutation-items.sh *` rule already covers the new mode) and `scripts/verdict.py` (it checks the last cell separately and stays unchanged). The test sites are `tests/acceptance/test_mutation_items.py`, whose `test_usage_errors` three-argument case still holds, `test_mutation_items_stamp.py` and `test_verdict.py`. All of these are named in Scope.

## Lint

`ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main <ticket>` exits 0 with no output. On the first run it flagged a missing `State upgrades are never skipped` invariant (set off by a backticked `templates/` in the search list) and example paths `a.py`. I rephrased both and did not add the invariant, because the ticket touches no template.

Diagrams: none (single component, outside the core control loop).
Open questions: none.
Overlap: none found with open tickets. ENG-228 (in_review, docs) is already a dependency.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-240-mutation-record-check.md
risk: standard
questions: 0
