# ENG-234 ticket (re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-234-merge-retry-milestone-prs.md

## Summary

"Retry Auto-merge for milestone PRs the Batch gate never judged" (Bug, component scripts, Milestone none, Risk high, about 60 LOC, no Depends on). This re-spec folds in the one gap from spec-gate-4: a stacked child merged in the same open-PR pass as its parent was judged and pinned only by manage.md prose.

**Choice:** I narrowed the ticket instead of adding an evidence-plus-pin script. The ticket now says no PR merges in the same pass as a PR below it, and states that choice at the top of Scope.

- **New tested code:** `scripts/next.py` gets one candidate helper. The `merge` rule and a new `next.sh <PROJECT_DIR> candidates` subcommand both use it. The subcommand reads only the graph and prints `#<pr>` for each `in_review` or `awaiting_merge` row with a numeric PR, any milestone, whose every `dependsOn` row in the graph is `integrated`.
- **Prose change:** the open-PR pass reads that list once, after the reconcile it follows (Mode `merge` step 1 when the pass goes through Mode `merge`) and before any merge. A child freed by a merge in this pass is not on the list. It waits for the next pass, where its own step 3 `checks-evidence.sh` call judges it at its rebased head.
- **Removed:** the bottom-up order and the same-pass child paragraph from respec 1.
- **Auto-merge exit 0:** the wait-and-merge of the next PR is excluded for the open-PR pass and Mode `merge`. The Rebases Auto-merge caller, with its rebase-agent launches, still runs after a merge.
- **Defense in depth:**
  - The `merge.sh run` base guard from respec 1 stays.
  - So does the existing `--match-head-commit` pin. Together they cover a list read out of order.

**Criteria:**
- 2 new (respec 2): the `candidates` subcommand's selection, its exits and its `dependsOn` hold-back; and agreement between the merge rule's `why:` set and `candidates` on the same state.
- 1 rewritten (respec 2): the manage.md prose criterion.
- Unchanged: the merge-pick regression, decline parity, lean, `dependsOn` hold-back on `why:`, the `merge.sh` base guard, the property model, the byte budget, and invariants.

**Other Scope:** the doc and test sites are unchanged from respec 1. Two additions:
- the `next.py` `USAGE` and header now cover the subcommand;
- `test_usage_errors_exit_2_with_empty_stdout` gains a `candidates` row.

The search found no other doc that lists `next.sh` subcommands. The allow rule `Bash(bash $scripts/next.sh *)` already covers the call.

## Diagrams

One read/act/record flowchart covering the `next.py` pick rules, the open-PR pass and the merge path. It was updated to show the candidate list being read once before any merge, and PRs above a merged PR being rebased but not merged in that pass.

## Open questions

none

## Overlap

`ticket-lint --graph --spec` exited with warnings only:
- **9 `sibling-overlap` warnings** with ENG-225, 226, 227, 228 and 233 on `commands/manage.md`, `docs/guide.md` and `tests/acceptance/test_load_budget.py`. These stand, as the ticket's "Dependencies with open tickets" paragraph explains:
  - `manage.md` and `guide.md` are REPO.md `hubFiles`, and the sections are disjoint, so the conflicts are mechanical.
  - No sibling edits `MANAGE_LIMIT`.
  - A `Depends on` the other way would stall ENG-225 and ENG-228, which are milestone PRs this bug strands.
- **1 review-only warning** on the manage.md criterion. That criterion covers prompt prose, which no test can run.

ENG-236 and ENG-237 depend on this ticket. Neither relies on same-pass child merging (checked by search), so the narrowing changes nothing for them.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-234-merge-retry-milestone-prs.md
risk: high
questions: 0
