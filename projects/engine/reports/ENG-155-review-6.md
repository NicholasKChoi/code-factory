# ENG-155 review 6

- Branch `eng-155-manage-driver-handoff-and-guide`, tip f98572e7dd32308c2cab1e7008716ea0a1cc0429, base origin/main (7992c24). Full review, risk high.
- Scratch: `worktrees/review-eng-155-manage-driver-handoff-and-guide` (removed after this report).

## Blocking findings

1. `commands/manage.md:316-321` - contract - The new `done`-first reason says a lost `ci` or `auto-merge` line is recovered because "the passes over open PRs (the Open-PR pass, with Auto-merge's checks-evidence CI wait) still find it". manage.md says otherwise. The Open-PR pass (manage.md:1234-1240) runs only in a drive pass whose pick is `retro`, and its candidates are only `milestone=none` rows. Auto-merge's three callers (manage.md:1602-1604) are Batch gate step 5, babysit GREEN, and that pass. Nothing restarts babysitting of an `in_review` row. The driver's Batch gate takes milestone rows (run-pass.py `fast_path`, design M4 Stage groups 4) and writes `ci` and `auto-merge` lines for them (run-pass.py:1243-1246, 1343). So for a milestone row, a stop after `done` loses the CI babysit and the merge for good, and for a standalone row the recovery waits for a terminal `retro` pick. Criterion 8 requires this exact reason ("a lost line is recovered by the open-PR passes and Auto-merge's own preconditions"), so no true wording satisfies it. Direction: spec gap 1.
2. `commands/manage.md:300` - contract - "`state`: nothing beyond retiring the line; the row's status puts it in the usual flow." This is false for the driver's usage-limit `state` lines. `prepare_impl` sets the row `in_progress` before the launch (run-pass.py:984). A session that then hits the limit, or is skipped or left in flight because of it, gets a `state ... usage-limit` line (run-pass.py:793, 812, 1499) with the row still `in_progress`. No manage.md gate routes `in_progress`: the only rule is "Set `in_progress` when you launch the implementer" (manage.md:738). `next.sh` and the Gate order table do not route it either. run-pass.py's own prescan exits 10 on an `in_progress` row (run-pass.py:678). After `done`, the row stalls in `in_progress`: every driver pass falls back to a session that does nothing for it, the loop drains, and nothing reaches Needs you. The ticket's Scope 3 prescribes this routing. Direction: spec gap 2.
3. `commands/manage.md:294-295` - contract (text) - "The driver changed nothing for that return, so the routing starts from the return, with one exception: ..." For a suite `fail: spec-gap` the driver sets the row `needs_spec` and then writes a `return` line (run-pass.py:1223-1224), so there is a second exception. The sentence comes from ticket Scope 3, so it is listed as mechanical spec gap 3. Replacement text: "The driver changed nothing for that return, so the routing starts from the return, with two exceptions: for a suite `fail: spec-gap` line the driver already set the row `needs_spec`, which the routing's own `needs_spec` step finds made; and for a batch tech-lead line, rows the driver already set `in_review` (with their `openPRs` entries) are not routed again; only rows still `tested` are." Facts kept: the routing starts from the return; batch tech-lead rows already `in_review` with `openPRs` entries are not routed again; only rows still `tested` are.
4. `scripts/driver-handoff.py:19` - contract (text) - "Any empty field (two spaces in a row) is malformed." The code splits at most 6 times (`line.split(" ", 6)`, :54), so two spaces inside or at the start of the why are valid. I ran it: `h1 E error - - - a  b` and `h2 E error - - -  why` both print `line:` with exit 0. Replacement text: "Any empty field among the first six (two spaces in a row before the why) is malformed; spaces inside the why are kept." Facts kept: an empty field is malformed. This is not a spec issue. It would be a Required fix if the verdict were REQUEST_CHANGES, and it should land in the same rework as the re-spec.

## Acceptance criteria

1. pass - `ListTest.test_one_valid_line_of_each_kind_prints_in_file_order` (all five kinds out of key order, plus a blank line) and `test_malformed_lines_exit_3_and_valid_lines_still_print` (13 rows, each malformed line between two valid ones, asserting the exact stdout and exit 3), and `test_no_file_exits_1_with_no_output`. The implementer's record has a failing break for each row.
2. pass - `test_lines_the_driver_writes_are_valid`: six subtests (return, error with `-` agent and report, state with `-` fields, batch id, ci, auto-merge), each asserting the exact `line:` output and exit 0. I checked them against run-pass.py's `add_handoff` and `write_handoff` forms (:513, :1356), and every agent the driver launches (`LAUNCH_INPUTS`) is in `AGENTS`.
3. pass - `DoneTest` removes h1 and keeps the order, and h10 survives (the whole key is matched, not a prefix); the last line deletes the file; an absent key or no file exits 1 and the bytes are identical.
4. pass - `test_rerun_of_a_retired_key_is_a_no_op`.
5. pass - `test_failed_rewrite_exits_4_and_keeps_the_file` patches `os.replace` in-process (no read-only dir) and asserts exit 4, the content unchanged, and no temp file left.
6. pass - `UsageTest` has six rows covering both subcommands and asserts exit 2, empty stdout, and the file unchanged.
7. fail (literal) / spec gap - `allow.sh` writes the rule (scripts/allow.sh:79), and the implementer's record shows `test_allow_coverage` failing on the two new calls when the rule is removed. But "the `init.md` and `upgrade.md` base-group lists name every no-flag script `allow.sh` writes" is not met by `upgrade.md`: its always-looked-up and no-flag lists (upgrade.md:38, 47) omit graph, locate, ci-wait, pr-comments, serve stop/status, lock, checkout, state-version, upgrade-plan, tree-record, mutation-items, ticket-lint, and control. The implementer added only `driver-handoff.py` and recorded this as an interpretation. Ticket Scope 2 says "each names every script `allow.sh` writes without a flag". See spec gap 4.
8. fail - every element is stated (manage.md:265-326), but the stated recovery reason for `done`-first `ci`/`auto-merge` lines is false (finding 1), and the criterion requires it.
9. pass - manage.md:895-901 and templates/ticket.md:84-87.
10. pass - manage.md:1160-1162, :1296-1299, :1331-1342, :1862-1865; guide.md:72-73, :142, :449-455, :474-475, :482-501. A grep of guide.md, manage.md, and README.md for `drive once` / `claude -p` / `drive-loop.sh` finds no unconditional "every pass is a session" statement left. The guide's GATES and BATCH rows name `verdict.py`.
11. pass, except as findings 1-3 - no other agent, pipeline, or reference states the handoff routing (grep `driver-handoff|Driver handoff`). The `auto-merge` kind routes only to Batch gate step 5 Auto-merge, so the diff adds no new open, ready, or merge path. New prompt calls use `${CLAUDE_PLUGIN_ROOT}/scripts/...`.

## Invariants touched

- Rules agree across agents: the rule texts agree with each other, but findings 1-3 are statements that disagree with manage.md's own Open-PR pass and Auto-merge sections and with run-pass.py.
- Merging stays gated: holds.
- Plugin paths stay portable: holds (manage.md, templates/ticket.md).
- State upgrades are never skipped: holds. templates/ticket.md changes only a comment that describes a section form no existing ticket holds; no REPO.md field or state format changes.

## Mutation record check

I ran `mutation-items.sh` on the task checkout against origin/main: 39 items. Every item has a row in the Mutation checks table of `ENG-155-implementer-5.md`, failing at its own `file:line`. The test:164 row fails in the `content()` helper (test:38) that the 164 assertion calls, which is that assertion's own check. No missing or empty rows.

## Lint

`commands.lint` passed with shellcheck present (exit 0, no output).

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section did not run.

## UI inspection

Not run: `commands.preview` is empty and the diff changes no browser UI.

## Non-blocking notes

- `scripts/driver-handoff.py:85-98`: a handoff file that holds only blank lines makes `list` exit 0 with no output. No `done` runs, so the file never goes away, and run-pass.py's prescan exits 10 on every later pass with nothing under Needs you. run-pass.py never writes such a file and `done` deletes it once no non-blank line is left, so this only happens after a hand edit. It could exit 1, or report the file under Needs you.
- `commands/manage.md:314-315`: "A stop before `done` repeats only a state write the next pass's routing finds already made." For a `return` routed through Rework in place (manager-written Rework plus a `reworkCount` bump), no rule makes that write idempotent. The window is short. A re-spec could say the routing checks for a Rework that already cites the line's report.
- A drive pass whose pick is `run` reaches the Driver handoff twice: before the pick (manage.md:271) and at Mode `run`'s start (:1094). "route no further line this pass" stops a failed `done` from being routed again in the second call, but one call per pass would be simpler to read.
- `scripts/driver-handoff.py:114`: `mkstemp` creates the file 0600, so a rewrite leaves the handoff file 0600 instead of the umask default. Git ignores the mode bits, and only the same user reads the file.
- guide.md:142: the LOOP row's list of what `run-pass.py` calls leaves out `bot/board.py list` (run-pass.py:640). That file is not under `scripts/`, so the list is not wrong.
- run-pass.py:812 writes a `state` line with an agent and a report set. `list` accepts it; the implementer noted this too.

## Coverage

- Reviewed in full:
  - scripts/driver-handoff.py
  - tests/acceptance/test_driver_handoff.py
  - scripts/allow.sh
  - commands/init.md
  - commands/upgrade.md (Permissions check)
  - commands/manage.md: the diff hunks, plus the Plugin script calls / Denied call, Files, Run log, Rework in place, Mode `run` step 0, Mode `drive`, Open-PR pass, Batch gate step 5, Auto-merge, Mode `babysit`, Fresh-session loop, and Mode `status` sections they rely on
  - templates/ticket.md
  - docs/guide.md
- Checked the claims against scripts/run-pass.py (handoff writers, stage 2-4, usage-limit paths), scripts/drive-loop.sh (header), and design/M4.md.
- REPO.md review checklist: Every diff steps applied (no REPO.md field change, readers grep, plugin paths, rule consistency). Engine prompts and Scripts sections applied. Bot and Hook sections do not apply.
- Did not run: acceptance or unit tests (I judged them by reading and from the implementer's record), and LSP (not available).

## Spec gaps

- Scope 3 and criterion 8, `done` timing for `ci` and `auto-merge`: the stated recovery (the Open-PR pass and Auto-merge find a lost line) is false for milestone rows. The Open-PR pass runs only before a terminal `retro` and only on `milestone=none` rows, and nothing restarts babysitting. The spec must decide one of two things. Either a `ci`/`auto-merge` line is retired after its routing (accepting that a stop can repeat a babysitter launch or a merge attempt, which Auto-merge's PR-open and head-pin preconditions guard), or a lost line is accepted as leaving the PR to the owner, as a drive pass's CI wait that hits its bound already does (manage.md Mode `babysit`, exit 124). Then reword criterion 8 to match. The ticket agent decides, and escalates to the owner only if it changes the accepted-loss policy.
- Scope 3 `state` routing: a driver usage-limit `state` line can leave its row `in_progress` (run-pass.py:793, 812, 984, 1499), and no manage.md gate routes `in_progress`, so "the row's status puts it in the usual flow" fails and the row stalls silently. The spec must decide how the Driver handoff routes a `state` line whose row is `in_progress`: for example, relaunch the implementer as for `ready`/`rework`, set the row back to its pre-launch status, or put it under Needs you. It must also add a criterion for that case. run-pass.py is out of scope, so the fix belongs to the manager's routing.
- Scope 3, `return` routing sentence: "The driver changed nothing for that return" must also name the suite `fail: spec-gap` case, where run-pass.py:1223 already set `needs_spec`. Fix: add that second exception beside the batch tech-lead one in Scope 3 and in manage.md's `return` bullet. [mechanical]
- Scope 2 and criterion 7, the upgrade.md lists: the spec must decide whether "each names every script `allow.sh` writes without a flag" means every base-group script, which adds about 15 lookups (graph, locate, ci-wait, pr-comments, serve stop/status, lock, checkout, state-version, upgrade-plan, tree-record, mutation-items, ticket-lint, control) and their missing-rule costs to the upgrade Permissions check, or only the scripts ENG-151, ENG-154, and this ticket add. In the second case, reword criterion 7 to say so. The ticket agent decides.

## Verdict
verdict: NEEDS_SPEC
tip: f98572e7dd32308c2cab1e7008716ea0a1cc0429
