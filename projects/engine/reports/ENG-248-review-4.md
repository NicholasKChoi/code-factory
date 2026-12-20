# ENG-248 review 4

- Branch `eng-248-manage-load-state-pointers`, tip `2795bebb59929b55df86aaa9d75a7a3b01351157`, base `origin/main` (`2489f11`). Full review (first review of this ticket).
- Type Chore, prose only: one file, `commands/manage.md` (168 insertions, 239 deletions).

## Blocking findings

1. `commands/manage.md:89` - contract - (not text-only: exact replacement text plus a byte trim the implementer chooses) - Auto-upgrade step 1 dropped the mode-name list for the lock. At base it read "under the mode's own name (`run`, `drive`, `babysit`, `merge`, `milestone <id>`, `debug`, `retro`, `discover`; `next` under `next`)". That list is the only place in the plugin that says which `<mode>` word each mode passes to `lock.sh acquire`. Manager lock (`manage.md:142`) only shows a `<mode>` placeholder, `lock.sh`'s header says only `<mode>`, and Mode: `debug <bug>` / `discover [<scanner>]` say nothing about the lock. The new text "(`milestone <id>` with its id)" no longer tells a reader whether `debug <bug>` locks as `debug` or with its bug text, or whether `discover <scanner>` includes the scanner. Trace: `/code-factory:manage engine debug "board posts twice"` with a migration pending. Following the new prose, the reader can record the lock's mode as the whole bug text, which then shows up in `lock.sh status`, in the `held ... mode <mode>` lines of `upgrade-plan.sh`, and in the footer. This fails criterion 3 (no header states the dropped rule) and criterion 5 (the removed sentence was its rule's only statement).
   - Direction: replace "under the mode's own name (`milestone <id>`\n   with its id)" with "under the mode's own name (`run`, `drive`,\n   `babysit`, `merge`, `milestone <id>` with its id, `debug`, `retro`, `discover`; `next` under `next`)".
   - Facts to keep: the lock is taken now, not later in the mode; `HELD` stops the pass as Manager lock says, with no migration run; `milestone <id>` carries its id.
   - Byte budget: this adds 87 B and finding 2 adds 30 B, so the cut drops from 7,049 B to 6,932 B against `c04359b`, below criterion 1's 7,000 B. Trim at least 68 B more inside the six sections, cutting only restatements under the ticket's rule. For example, shorten the phase examples in Manager lock (`manage.md:145-147`); they are examples, not a rule. Record the new before and after bytes.
2. `commands/manage.md:248-249` - contract - (text) - The Driver handoff opening sentence lost its qualifier "after it began changing state". It now says `run-pass.py` "writes `$PROJECT_DIR/reports/driver-handoff.md` for each item it met off its fast path", but the code does not do that. `run-pass.py`'s docstring (Prescan, lines 40-46) says the first prescan condition that holds is "exit 10, `reason: <condition>`, nothing written". For example, an answered board item, a moved base, or an unknown status gets no handoff line. The edited sentence says more than the code does.
   - Direction: replace "for each item it met off its fast path, and exits 10" with "for each item it met off its fast path after it began changing state, and exits 10".
   - Facts to keep: the driver writes the file; it exits 10 at its prescan while the file exists; every later driver pass falls back to a session until the lines are routed.

## Acceptance criteria

1. At least 7,000 B smaller than at `c04359b`, and `test_load_budget.py` passes: **pass** today. My own measurement (`/tmp/review-ENG-248/measure.py`, heading to next heading) matches the implementer's: 29,765 B at `c04359b`, 29,956 B at `2489f11`, 22,716 B at the tip, so 7,049 B smaller than `c04359b`. `test_load_budget.py` ran 4 tests, OK. The margin is 49 B, which the fixes above use up (see finding 1).
2. `test_allow_coverage.py` passes and pre-existing tests keep their assertions: **pass**. 19 tests OK. No test file is in the diff. Every `bash|python3 ${CLAUDE_PLUGIN_ROOT}/...` call in `manage.md` is the same set at base and tip (diffed both).
3. Each cut passage's target header states the dropped rule: **fail** (finding 1). I read each cut against its header and these hold:
   - `upgrade-plan.sh`: line forms, `stop`, `held`, exits 0, 2, 4.
   - `lock.sh`: re-acquire, `--wait`, the lease, the design lane, and that a drive-loop pass's release leaves the lock to the loop.
   - `pass-context.sh`: units with their descriptions, the no-unit points, the stdout forms.
   - `agent-cap-guard.sh`: the denied agents and why.
   - `agent-foreground-guard.sh`: the 10-minute kill.
   - `drive-loop.sh`: the `issue:` for unfinished background agents and the immediate next pass.
   - `driver-handoff.py`: grammar, the exits of `list`/`route`/`done`, `route` changes no file, PR states, a second `done` is a no-op.
   - `question-bot.sh`: start, restart, `--respect-manual`, `--only`/`skipped:`, exits 4 and 5.
   - `board.py`: cap, `queued`, promotion order, handoff/repro always open.

   The mode-name list has no header behind it.
4. Every output line or exit the manager acts on keeps its action: **pass**. I checked each line and exit:
   - `state-version.sh`: first call, step 5 re-run.
   - `upgrade-plan.sh`: exits 0, 4, other, denied.
   - `lock.sh acquire`: `ACQUIRED`, `HELD`, other exit, `phase` `NOT HELD`.
   - `pass-context.sh`: 0, 3, 1, 2, denied, and the guard denial.
   - `driver-handoff.py list`: 1, 0/3, 2/other.
   - `driver-handoff.py route`: retire, relaunch, route, 1, other.
   - `driver-handoff.py done`: 0, 1, other.
   - `question-bot.sh start`: 0 including skip, 4, 5, other.
   - `board.py add`: queued, and the `links=` retry.

   The exit-5 "file once, skip one already open" dedupe now rests on Mode: `drive` Handoffs ("Skip one `$B list` already shows ..."), which states it.
5. No rule in two of these sections, and no removed sentence was the only statement of its rule: **fail** (finding 1). The `questionBoard` "never a poll" sentence moved from Files into Question board and is now stated once. Other removals checked against other statements:
   - "Reports of one id share one counter": common.md Reports.
   - The `whether or not $PROJECT_DIR exists` in New project: Load state, `manage.md:74-75`.
   - The queued item's work waiting: the `run`/`drive` bullet "open or queued", plus Filing's skip rule.
   - The repro item's purpose: debug pipeline and agent.
6. Only `commands/manage.md` changed, no Markdown file added, and every cross-reference still resolves: **pass**. `git diff --name-only` lists only `commands/manage.md`. Every heading and bold label is kept. These references still resolve:
   - `pipelines/milestone.md:25` "Question board, Cap", `:103` and `:196` "Manager lock", `:149` "Question board".
   - `pipelines/debug.md:27` "Question board".
   - `docs/guide.md:155` "New project", `:591` "Driver handoff".
   - `scripts/run-pass.py:79` "manage.md Files".
   - `scripts/agent-cap-guard.sh:5` "Context cap checkpoints".
   - `commands/upgrade.md:11` "Load state".
7. No INVARIANTS.md regressions: **pass**, see below.

Chore check: apart from finding 1, no behavior the owner sees changes, and no pre-existing test assertion changes.

## Invariants touched

- Rules agree across agents: holds once finding 1 is fixed. The moved poll rule now agrees in one place, with the `designQuestions: chat` exception included. I found no contradiction in agents/, pipelines/, references/, or docs/ for the trimmed rules.
- No owner answer is lost: holds. No `bot/` change. Answer routing, the closing board check, chat answers, and the follow-up ordering are kept.
- Merging stays gated: holds. The diff adds no `gh pr create|ready|merge`, and Auto-merge routing for `auto-merge` lines is unchanged.
- Plugin paths stay portable: holds. No absolute path is added, and every plugin path is `${CLAUDE_PLUGIN_ROOT}/...`.
- State upgrades are never skipped: not touched (no template, migration, or state-format change).

## Mutation record

`mutation-items.sh check <task checkout> origin/main ENG-248-implementer-3.md` exited 0 with no output: no test items, so there is no record to check.

## Lint

`commands.lint` ran in the review scratch and passed: bash -n, py_compile, shellcheck (installed), `test_allow_coverage.py` 19 OK, `test_load_budget.py` 4 OK, and `migration-check.sh` exit 0.

## Bot reconciliation

REPO.md has no `reviewBot` block, so there is nothing to reconcile.

## Non-blocking notes

- `manage.md:150-151` (Manager lock, `HELD`): "tell the user who holds it" dropped "(the printed holder, mode, phase, and time)". The `HELD <holder summary>` line carries the summary, so relaying it keeps the behavior. Restore it if the bytes allow.
- `manage.md:373-374` (`state` kind): "an implementer launch it skipped" now names the driver rather than the usage limit. `run-pass.py` also writes `state` items for `dependsOn not integrated`, `rework on open PR`, and `Batch gate not fast path`, so the new wording is no less true. Noted only because the edit changes the subject.
- `scripts/pass-context.sh` header (not in the diff) lags the removed manage.md text for Rebases: the removed text named "a merge whose open PRs are not yet rebased" and "reconciled-merge" ones ending in babysitting. The Rebases section itself still states its triggers. This is a possible follow-up to bring the header current.
- Auto-upgrade step 4 dropped "(or `REPO.md` `stateVersion`)". `state-version.sh` reads `current` from that field, so the source is the same.

## Coverage

- Files reviewed:
  - `commands/manage.md`: the whole diff, plus surrounding Load state, Final summary, Mode: `drive` Handoffs, and the Mode sections.
  - Headers read against the cuts: `scripts/upgrade-plan.sh`, `state-version.sh`, `lock.sh`, `pass-context.sh`, `agent-cap-guard.sh`, `agent-foreground-guard.sh`, `drive-loop.sh`, `driver-handoff.py`, `run-pass.py`, `question-bot.sh`, `bot/board.py`.
  - `commands/upgrade.md` steps 2-3.
  - The citing lines in `pipelines/milestone.md`, `pipelines/debug.md`, and `docs/guide.md`.
- REPO.md Review checklist: I applied Every diff and Engine prompts. No REPO.md field or format changed, and no new step reads an unwritten file.
- UI inspection: not run, because `commands.preview` is empty and the change has no browser UI.
- LSP: not available.

## Required fixes

- [ ] commands/manage.md:89 - Replace "under the mode's own name (`milestone <id>`\n   with its id)" with "under the mode's own name (`run`, `drive`,\n   `babysit`, `merge`, `milestone <id>` with its id, `debug`, `retro`, `discover`; `next` under `next`)". Keep: lock taken now, not later; `HELD` stops the pass with no migration run. Then trim at least 68 B more within the six sections, cutting only restatements (for example the Manager lock phase examples at lines 145-147), so the cut stays at or above 7,000 B against `c04359b` after both fixes. Record each section's bytes again.
- [ ] commands/manage.md:249 - (text) Replace "for each item it met off its fast path, and exits 10" with "for each item it met off its fast path after it began changing state, and exits 10". Keep: the file is written; exit 10 at the prescan while it exists; later driver passes fall back to a session until the lines are routed.

## Verdict
verdict: REQUEST_CHANGES
tip: 2795bebb59929b55df86aaa9d75a7a3b01351157
text-only: no
