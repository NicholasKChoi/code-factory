# ENG-248: Point manage.md's load-state sections at script headers

- **Type**: Chore
- **Component**: commands
- **Milestone**: M6
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; No owner answer is lost; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 0 (prose only: about 30 KB of `commands/manage.md` is rewritten, 7,000 B or more removed; no script, test, or doc changes)
- **Depends on**: none
- **On merge**: none
- **Source**: `design/M6.md` Summary, Behavior rules ("manage.md shrink" rows) and byte target table; `plans/M6.md` outline I1

## Context

`commands/manage.md` is 178,119 B at `c04359b` and M6 cuts it to at most 120,000 B. The sections that load state and run the lock, handoff, and board (Load state, New project, Manager lock, Files, Driver handoff, Question board) restate what `pass-context.sh`, `state-version.sh`, `upgrade-plan.sh`, `lock.sh`, `driver-handoff.py`, `question-bot.sh`, and `bot/board.py` already state in their headers, and some rules twice inside manage.md. This ticket is prose only and changes no behavior: it replaces each restatement with a pointer to the header and keeps the manager's action per script output.

## Scope

Edit only `commands/manage.md`, only the sections named below (the other sections belong to the other M6 tickets and are left as they are). Measured at base, the six sections together are about 29,800 B.

Rule for every cut: before removing a passage, read the header (or module docstring) it restates and confirm the header states that rule; when it does not, the passage stays. Before removing a sentence, search `agents/`, `pipelines/`, `references/`, `commands/` (other than `manage.md`), and `docs/` for another statement of the rule; a sentence that is another reader's only statement stays. A rule stated twice inside these sections is kept once, where the manager acts on it, and the other place points to it. Each pointer names the script and says its header is the contract; the manager's action per output line or exit stays, as a short list or table.

Sections and the restatements to cut (examples of where to look, not a closed list):

- **Load state** (`## Load state`, with Auto-upgrade and Fallback): the restated exit codes and printed lines of `state-version.sh` and `upgrade-plan.sh` (what a plan line, a `stop` line, a `held` line, exit 2, or exit 4 means) and the repeated "what stopped the auto-upgrade" list. Keep: the fail-closed rule for a denied or unexpected first call, the `status` behavior, the lock-first ordering, and what the manager does after each outcome (run listed files, commit, re-run, fallback choice, Needs you items).
- **New project** (`### New project`): already short; trim only a sentence another section states.
- **Manager lock** (`### Manager lock`): the lease and `--wait` behavior and the `HELD`/`ACQUIRED` meanings that `lock.sh`'s header states. Keep: the call, the manager's action per output (continue, stop with the holder, `blocked: manager lock held`, `--force` only on the owner's word), the phase-recording rule, and the release-as-last-command rule.
- **Files** (`### Files`): the `pass-context.sh` unit list and "never check between ..." paragraph (its header lists the units and the points with no unit), and the `agent-cap-guard.sh` paragraph beyond the manager's action (its header lists the denied agents and why). Keep: which unit name to pass right before which launch, only in a drive-loop session, and the action on each exit (0 continue, 3 end through the Final summary with the **context cap** terminal condition and the `cap:` log line, 1 or 2 or denied continue with one `issue:`), the launch-prompt contract, the report-path rule, and the drive-pass foreground-launch rule.
- **Driver handoff** (`### Driver handoff`): the line grammar and the exit meanings of `list`, `route`, and `done` that `driver-handoff.py`'s docstring states. Keep: the call sequence, the manager's action per printed line and per exit, the routing by kind, the `done` timing per kind (the docstring does not state it; it stays prose), and the log line per handoff line.
- **Question board** (`### Question board`): the restated start rules of `question-bot.sh` (when it starts, skips, or leaves a bot alone, and what exits 4 and 5 mean) and the restated cap mechanics of `bot/board.py` (`queued`, promotion order, handoff and repro always open). Keep: the bold bullet labels other files cite (at least **Cap**; `pipelines/milestone.md` cites "Question board, Cap"), the `$B free` sizing rule for stages, the `priority=` guidance, the manager's action per bot exit (what goes under Needs you, when no `issue:` is logged), filing, the per-mode behavior, the closing board check, and answer routing.

Every `${CLAUDE_PLUGIN_ROOT}/scripts/` call these sections make stays, in the shape Plugin script calls states, so `tests/acceptance/test_allow_coverage.py` keeps finding its allow rule. Keep every heading these sections have, and every cross-reference other files make to them (for example `scripts/run-pass.py` names "manage.md Files", `docs/guide.md` names "Driver handoff", `pipelines/milestone.md` and `pipelines/debug.md` name "Question board").

Tests: no test change. Searched `tests/` for readers of `manage.md`: only `test_load_budget.py` (size) and `test_allow_coverage.py` (script calls) read it, and neither asserts wording. Never add a test that asserts wording in a command file.

Docs: cutting restatements makes no doc untrue, since each rule stays in its script header. `docs/guide.md` and `README.md` quote none of the cut passages.

**Out of scope:** every other `commands/manage.md` section; script, test, and doc edits; lowering `MANAGE_LIMIT` (a later ticket in M6 does); moving prose to another Markdown file; changing what the manager does.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Together, the headings Load state, New project, Manager lock, Files, Driver handoff, and Question board of `commands/manage.md` are at least 7,000 B smaller than at base `c04359b` (the implementer's report records each section's before and after bytes). `python3 -m unittest discover -s tests/acceptance -p test_load_budget.py` passes.
- [ ] `python3 -m unittest discover -s tests/acceptance -p test_allow_coverage.py` passes, and the pre-existing acceptance tests keep their assertions (a Chore).
- [ ] For each passage removed or shortened, the script header it now points to states the rule it dropped (review reads the header against the removed text; the implementer's report lists each cut passage with its target header). A passage whose rule no header states was kept.
- [ ] Every output line or exit code of `pass-context.sh`, `state-version.sh`, `upgrade-plan.sh`, `lock.sh acquire`, `driver-handoff.py`, `question-bot.sh start`, and `board.py add` that the manager must act on at base still has its action stated in these sections; no action the manager takes at base is lost.
- [ ] No rule is stated in two of these sections, and no removed sentence was the only statement of its rule in `agents/`, `pipelines/`, `references/`, other `commands/` files, or `docs/` (review searches for each removed sentence's rule there).
- [ ] No Markdown file is added, no file other than `commands/manage.md` changes, and every `manage.md <section>` reference in `agents/`, `pipelines/`, `references/`, `docs/`, `scripts/`, and `bot/` to these six sections (or to a bold label inside them) still names a heading or label that exists.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-12-20 (review)

Source: reports/ENG-248-review-4.md; bounced tip: 2795bebb59929b55df86aaa9d75a7a3b01351157

### Findings
- commands/manage.md:89: Auto-upgrade step 1 dropped the list of lock mode names, which no script header states.
- commands/manage.md:249: Driver handoff lost "after it began changing state".

### Required fixes
- [ ] commands/manage.md:89 - Replace "under the mode's own name (`milestone <id>` with its id)" with "under the mode's own name (`run`, `drive`, `babysit`, `merge`, `milestone <id>` with its id, `debug`, `retro`, `discover`; `next` under `next`)". Keep: lock taken now, not later; `HELD` stops the pass with no migration run. Then trim at least 68 B more within the six sections, cutting only restatements (for example the Manager lock phase examples at lines 145-147), so the cut stays at or above 7,000 B against c04359b after both fixes. Record each section's bytes again.
- [ ] commands/manage.md:249 - (text) Replace "for each item it met off its fast path, and exits 10" with "for each item it met off its fast path after it began changing state, and exits 10". Keep: the file is written; exit 10 at the prescan while it exists; later driver passes fall back to a session until the lines are routed.
