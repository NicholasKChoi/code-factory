# ENG-257 ticket (report 4, re-spec 2)

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-257-reconcile-py-run-step-0-and-behind-dedupe.md`

## Summary

"reconcile.py does run step 0 bookkeeping and the behind: dedupe" (scripts, M6, high risk, about 430 business-logic lines, depends on ENG-246 and ENG-251). I folded in all five gaps from spec-gate report 3:

1. **Write order (gap 1).** Each write now prints its line, flushed, right after it. The order is: 0.1 rows, then each merged PR (`set integrated`, then the `openPRs` entry removal, then its `integrated` and `rebase-above` lines), then `awaiting_merge`, then archive, then `lastBaseSha` last, then the `behind`, `refresh`, and `base` lines.
   - A failed write exits 2. Stdout then holds only the lines of writes that completed, and `lastBaseSha` is unchanged.
   - An `integrated` row that still has an `openPRs` entry finishes on rerun, so its old tip and lines are not lost.
   - The manager acts on every printed line at any exit.
   - New criterion 8 is the test where the second `set` fails.
2. **Merged and the read forms (gap 2).** Merged now means `state` `MERGED`. Both `gh pr list` forms have their `--state`, `--json` fields (plus the signal field) and `--limit` rule stated. New criterion 6 checks the argv.
   - I also found and fixed something the gate missed. `gh pr list` returns the newest PRs first, so no `--limit` can guarantee that older tracked PRs are included. A tracked PR missing from the list result is now read with one `gh pr view` call (Unverified assumptions and criterion 6 updated).
3. **REPO.md (gap 3).** It is read at `<PROJECT_DIR>/../../REPO.md`, the same way `merge.sh` reads it. An absent or empty field means `undraft`. `approve` means `reviewDecision` is `APPROVED`. `label:<name>` means a label with exactly that name. A missing REPO.md exits 2.
   - **This departs from the gate's proposed fix:** a value of an unknown form exits 2 instead of being treated as `undraft`. PROJECT.md Decisions (2026-11-23) says the hand readers reject any form they do not know, and that owner decision outranks the gate's suggestion. Criteria 4 and 14 cover this.
4. **Dedupe line matching (gap 4).** A line counts when it holds `behind: #<n> ` at its start or after a time prefix. Text after the `at <tip>` token is ignored, and `#12` cannot match `#123`. Criteria 12 and 13 now include time-prefixed lines with trailing text.
5. **Decisions left in prose (gap 5).**
   - (a) The rule "ignore `rebase-above` after `merge.sh run` exit 0" moved into the script as a new `--skip-rebase-above <pr>` flag, which drops only that PR's line (criterion 2).
   - (b) Filing a merge whose base is not `baseBranch` under Needs you stays in the prose by design. New criterion 3 pins the line it keys on: the `base` field set, with no `rebase-above` line.
   - (c) The babysit-in-flight skip stays in the prose by design; the M6 design gives it to the manager. Scope says so.
   - Criterion 15 names these as the only two decisions left in the prose.

Changed criteria are tagged `(respec 2)`, and a `## Re-spec 2 - 2026-12-20` section was added.

## Diagrams

One read/act/record flowchart (core control loop), updated: each write prints its line right after it, `gh pr view` fallback, an exit-2 edge, and `lastBaseSha` before the selection lines.

## Open questions

- designer: confirm `--skip-rebase-above <pr>` (name and meaning) and add it to `design/M6.md`'s `scripts/reconcile.py` usage and caller row. It is a name the design does not have, and ENG-256 will call it.

## Overlap with existing tickets

- **ENG-256** (needs_spec, depends on ENG-257) still says the `rebase-above` line "is ignored" at its after-merge `reconcile.py run` call sites. Once the designer answers, its re-spec should pass `--skip-rebase-above <pr>` there instead.
- **Sibling-overlap lint warnings, left standing.**
  - `commands/manage.md` and `docs/guide.md` are `hubFiles`, and each ticket owns different sections of them. That covers ENG-247/248/249/252/253/254/255, so the rebase agent resolves any conflicts mechanically.
  - The `TASK-GRAPH.md`, `checkpoint.json`, `declines.py`, `merge.sh`, and `test_load_budget.py` overlaps are reads or mentions, not edits of the same lines. This matches spec-gate 3's note.

## Lint

- `ticket-lint.py --graph --spec` reports no errors. It first rejected the open-question bullet prefix, which I fixed.
- Warnings left standing:
  - **LOC 430:** the estimate says why it stays one unit (one ordered read/write/print sequence with one rerun rule).
  - **Review-only on criterion 15:** that criterion covers `manage.md` prose, and the decisions behind it are tested by criteria 1 to 14.
  - **Open question not none:** the designer question decides the after-merge call's argv, not run step 0's main path.
- I searched tests, agents, commands, pipelines, references, docs, README.md, and scripts for `lastBaseSha`, `behind: #`, `humanReviewSignal`, `rebase-above`, and `reconcile`. No test pins changed behavior. `scripts/run-pass.py`'s mention of `lastBaseSha` in its header stays true. The REPO.md template's `humanReviewSignal` comment also stays true.
- Self-check items 1 to 17: not run by me (risk `high`; spec-gate runs them).

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-257-reconcile-py-run-step-0-and-behind-dedupe.md
risk: high
questions: 1
