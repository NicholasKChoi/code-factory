# ENG-248 review 6

- Branch `eng-248-manage-load-state-pointers`, tip `93f7ef76e1abaabcf8cdc91fe1937bdf2082a9ed`, base `origin/main` (`2489f11`). Full review after Rework 1. This gate bounced the previous tip, `2795beb`, in review 4.
- Type Chore, prose only: one file, `commands/manage.md` (166 insertions, 239 deletions).

## Blocking findings

None.

## Rework 1 fixes

1. `manage.md:89`: the mode-name list is restored verbatim as the Required fix gave it. "Take the manager lock now ... instead of later in the mode" and "`HELD` stops the pass ... with no migration run" both survive.
   - The 68 B offset trim is in Manager lock `phase` / `NOT HELD` (`manage.md:152`). It now reads "with no holder, acquire again; with a holder, stop as for `HELD`".
   - The text it dropped was "the lease lapsed (the machine slept)" and "another manager took over". `lock.sh`'s header covers both: lines 49-54 state the lease and that "A lapsed lease that nobody took over comes back on the owner's next renew or phase". The `phase` branch (`lock.sh:275-277`) prints `NOT HELD[: <holder>]`.
   - Both actions (acquire again; stop as for `HELD`) are unchanged.
2. `manage.md:247`: "after it began changing state" is restored verbatim. The file write, the exit 10 at the prescan, and the session fallback until the lines are routed all survive.

The delta `2795beb..93f7ef7` touches nothing else.

## Acceptance criteria

1. Cut of at least 7,000 B against `c04359b`, and `test_load_budget.py` passes: **pass**.
   - I measured heading to next heading. Sections at `c04359b` / tip: Load state 5079/4598, New project 693/655, Manager lock 2071/1596, Files 7895/5657, Driver handoff 6844/5168, Question board 7183/5087.
   - Total 29,765 B down to 22,761 B, a cut of 7,004 B. This matches the implementer's table.
   - `test_load_budget.py`: 4 tests OK.
2. `test_allow_coverage.py` passes, and pre-existing tests keep their assertions: **pass**.
   - 19 tests OK. No test file is in the diff.
   - The set of `bash`/`python3 ${CLAUDE_PLUGIN_ROOT}/...` calls in `manage.md` is the same at base and tip (diffed).
3. Each cut passage's target header states the dropped rule: **pass**. Review 4's header-by-header check still holds, and the rework added only the `NOT HELD` trim, which is covered by the `lock.sh` header.
   - I re-read these headers against the cuts: `pass-context.sh` (units with designer/planner and standalone/docs/milestone tickets, no-unit points, stdout forms); `driver-handoff.py` (`OPEN|MERGED|CLOSED`, `PR_STATES`); `board.py` (cap of "missing, 0, or none: no cap").
   - The restored mode-name list removes review 4's failure.
4. Every output line or exit the manager acts on keeps its action: **pass**. These are the same actions review 4 listed. The rework changes no action.
5. No rule in two of these sections, and no removed sentence was its rule's only statement: **pass**. The mode-name list, the only finding last time, is back.
6. Only `commands/manage.md` changed, no Markdown file was added, and cross-references resolve: **pass**.
   - `git diff --name-only` lists only `commands/manage.md`.
   - Every heading and bold label line (`#`, `**X**`, `- **X**`) is identical at base and tip (diffed).
   - The citing lines review 4 listed still resolve.
7. No INVARIANTS.md regressions: **pass** (below).

Chore check: no behavior the owner sees changes, and no pre-existing test assertion changes.

## Invariants touched

- **Rules agree across agents**: holds. The `NOT HELD` handling agrees with `lock.sh`. The lock mode names are back where they are acted on. I found no other statement in agents/, pipelines/, or references/ that contradicts the trimmed prose.
- **No owner answer is lost**: holds. There is no `bot/` change, and answer routing and the closing board check are kept.
- **Merging stays gated**: holds. The diff adds no `gh pr create|ready|merge`.
- **Plugin paths stay portable**: holds. No absolute path is added.
- **State upgrades are never skipped**: not touched.

## Mutation record

I ran `mutation-items.sh check <task checkout> origin/main ENG-248-implementer-3.md ENG-248-implementer-5.md`. It exited 0 with no output: there are no test items.

## Lint

`commands.lint` ran in the review scratch and exited 0. It covers `bash -n`, `py_compile`, shellcheck, `test_allow_coverage.py` (19 OK), `test_load_budget.py` (4 OK), and `migration-check.sh`.

## Bot reconciliation

REPO.md has no `reviewBot` block, so there is nothing to reconcile.

## Non-blocking notes

- `manage.md:89` and `manage.md:247` are now unwrapped long lines (about 230 and 135 characters), while the rest of the file wraps near 105. This is cosmetic; rewrap if the file is touched again.
- `manage.md:317` (Driver handoff, `ci` done timing): "babysit has ended: GREEN ..., an exit 124, a denied call, a step-1 stop report, or an ESCALATE" became "ended with any result".
  - That also covers babysit endings the base list left out, such as the exit-5 config end and a twice-malformed babysitter report.
  - The governing clause "after the routing ends for that PR this pass" is unchanged, and it already reads that way, so I see no behavior change.
- `manage.md:255` (Files, `debug` unit): the parenthetical "(the ticket launch after its CONFIRMED is that return's routing)" is gone.
  - `pass-context.sh`'s header still makes this follow: `ticket-stage` lists only the standalone, docs, and milestone tickets stages, and "between an agent's return and its routing" gets no unit.
  - Even so, a reader now has to infer it. Restore it if bytes allow.
- The review 4 notes still stand:
  - `HELD`: "(the printed holder, mode, phase, and time)" was dropped.
  - The `pass-context.sh` header lags on the reconciled-merge Rebases trigger.

## Coverage

- Files reviewed:
  - `commands/manage.md`: the full branch diff and the rework delta, plus Mode: `babysit` (to check the `ci` done timing).
  - Headers: `scripts/lock.sh` (header and the `acquire`/`phase` branches), `scripts/pass-context.sh`, `scripts/driver-handoff.py`, `bot/board.py`.
  - `pipelines/debug.md`: the CONFIRMED step.
- I relied on review 4's header-by-header reading for the cuts the rework did not touch, and spot-checked them.
- REPO.md Review checklist: I applied Every diff and Engine prompts. No REPO.md field or format changed.
- UI inspection: not run, because `commands.preview` is empty and the change has no browser UI.
- LSP: not available.

## Verdict
verdict: APPROVE
tip: 93f7ef76e1abaabcf8cdc91fe1937bdf2082a9ed
