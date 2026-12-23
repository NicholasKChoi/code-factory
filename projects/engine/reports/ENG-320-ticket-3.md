# ENG-320 ticket report (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-320-rebase-awaiting-merge-after-failed-merge.md

The three mechanical gaps are folded in:
1. The new accepting model transition is marked `impls: ["py"]`. The no-decline refusal rows stay on both impls, and the model stays total. This is in the Scope tests line and in the model criterion.
2. The fork-form refusal criterion now also covers a `merge-failed` decline cleared by a later `resolved:` line. A mutation that ignores the `resolved:` line must fail it.
3. `references/manage/merge.md` Accepted cost is added to Scope, to the `Docs:` line, and to the doc criterion. Its example "an `awaiting_merge` PR that stays `DIRTY`" no longer holds for a merge-failed PR and is to be corrected.

A `## Re-spec 1` section is appended, and the changed criteria are tagged `(respec 1)`. `ticket-lint.py --graph --spec` exits 0 and prints no warnings. Its earlier ENG-304 `sibling-overlap` warning did not reappear, and I did not check why.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-320-rebase-awaiting-merge-after-failed-merge.md
risk: high
questions: 0
