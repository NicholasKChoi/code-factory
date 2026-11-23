# ENG-155 ticket (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-155-manage-driver-handoff-and-guide.md

## Summary

"Route the driver handoff in the manager and document the driver". Component: commands. Risk: high.
Size: about 180 LOC. Depends on ENG-154. What changed:

- **`driver-handoff.py list`** now validates ENG-152 Scope 13's seven-field grammar
  `h<k> <id> <kind> <agent|-> <report|-> <word|-> <why>`. That covers the key, the five kinds, the agent
  set plus `babysitter` and `-`, and the per-kind rules for return, ci, and auto-merge. This closes
  spec-gate gap 1.
- **`done <PROJECT_DIR> <key>`** retires one line by its `h<k>` key. Running it a second time is a no-op
  that exits 1.
- **Routing by kind** in manage.md Driver handoff:
  - return: gate routing.
  - error: the rerun counts as already made, so `issue:` plus Needs you.
  - state: nothing.
  - ci: Mode babysit.
  - auto-merge: Batch gate step 5.
  - A batch line is routed once. A batch tech-lead return routes only the rows still `tested`.
- **Decision (h)**: the end-state rule and every edit to the reader agents and common.md are removed.
  This closes hotspot 2(c). Rework in place and the template comment now only note the driver-written
  body: a Source line and Required fixes, no Findings.
- **Hotspot 2(a)**: new rerun-safety test. Run `done` on the middle key, then `list`, then `done` again
  on the same key.
- **Hotspot 2(b), resume judgment**: removed by contract. A `return` line means the driver changed
  nothing for it (ENG-152/153 tests pin this). The one partial case, batch tech-lead OPENED, is stated
  as "only rows still `tested`".
- **Failed-write test**: now names an injection that works under root.

12 criteria; 9 tagged `(respec 1)`.

Diagrams: a component flowchart, and a read/act/record flowchart of the load step with the kind routing.

## Lint

`ticket-lint.py --graph --spec origin/main`:
- First run: 3 errors. `bot/` named in the test-search line pulled in an invariant; reworded. Two bare
  `run-pass.py` mentions; marked as new.
- Second run: clean.

## Open questions

none

## Overlap

- ENG-150 owns Rework in place step 1 and the `criterion: <n>:` item form.
- ENG-152 owns the driver-written Rework, including the in-place Acceptance rewrite, and the handoff
  grammar. This ticket only reads that grammar.

No work is thrown away.
