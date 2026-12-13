# ENG-224 ticket report 1

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-224-filers-add-links.md`

## Summary

"Filers put links on research, handoff, and repro items": Feature, M5 (criterion M5.2), component agents, standard risk, about 80 prose lines, Depends on ENG-222 and ENG-223. The ticket is prose only. It has one Links rule in `templates/QUESTIONS.md` that holds the limits and the per-exit caller action once. Other files call `link.py` and point at that rule:
- `agents/research.md`: the permalink recipe and the "never link a state-dir file" and "one or two lines" limits are replaced by `link.py` calls.
- `commands/manage.md` Filing and Handoffs.
- `agents/debugger.md`.
- `pipelines/debug.md`.
- `docs/guide.md`: the research row, the `DBG` row, the scripts paragraph, and the board paragraph.

The plan's Design question 3 default is folded in: the research report link is added at filing through `link.py state`, and when that exits 3, which is usual because the report is unpushed, the item goes out without it. There is no re-link after the state push.

One criterion is runnable: the lint's allow-coverage test passes with the new calls. It passes at the base too, so it is a guard rather than a failing-at-base case. The other criteria are review-checked prose (lint warning `review-only`, which stands because they are prompts and docs).

## Decisions made

- **Guide edit**: yes, the guide needs one. ENG-222 left its edit to this ticket. Four sites go stale or incomplete:
  - the research agent-table row;
  - the `DBG` component-table row;
  - the paragraph on scripts that serve every agent;
  - the board paragraph on what an item carries.
- **"Answerable as is"**: ENG-223 deliberately left the 1900-character sentence in this rule untouched. It becomes untrue once `render()` keeps links and drops whole body lines, so Scope rewrites it here.
- **Failed add**: a failed `$B add` that carried `links=` is retried once without it and logged as an `issue:`, so a bad link never loses a question. ENG-223 keeps board.py's existing non-zero exit rather than pinning 2, so the prose says "fails", not "exits 2".
- **Depth `frame`**: the research agent makes no `code` or `preview` call, because it gathers nothing at that depth. It links only what the source names (`pr`, `state`).
- **No migration**: filers read the plugin's `templates/QUESTIONS.md`, not each board's copy of the rule list. ENG-223's migration covers the item-shape line.
- **RCA link**: it will usually exit 3 (uncommitted at the time of filing), the same as the research report. I followed the design's caller table and did not reorder commit and filing in `pipelines/debug.md`. That is listed Out of scope.

## Lint

`ticket-lint.py --graph --spec` reports no errors. Warnings that stand:
- `sibling-overlap` with ENG-225 and ENG-228 on `commands/manage.md` and `docs/guide.md`. Both files are `REPO.md` `hubFiles`, so the ticket stage adds no `dependsOn` for them and the rebase agent resolves the conflicts. ENG-228 edits the same Mode `drive` Handoffs paragraph, so the Handoffs criterion says not to disturb its design-handoff sentence.
- `review-only`: expected for prompt and doc criteria.

## Overlap with other tickets

- ENG-223 also edits `templates/QUESTIONS.md`. ENG-224 depends on it, so there is no conflict.
- No code is removed by another ticket.

## Diagrams

One small flowchart: filers, `link.py`, `links:`, and `board.py add`.

## Open questions

None.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-224-filers-add-links.md
risk: standard
questions: 0
