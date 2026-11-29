# ENG-186 review 9

- Branch `eng-186-enforce-context-cap-with-agent-hook`, tip `e5ac205e615f2d29036261ec6d518a7cd0c2b5a1`, base `origin/main` (`87de979`). Full review (first review of this branch).
- Scratch: `worktrees/review-eng-186-enforce-context-cap-with-agent-hook` (removed after this report).

## Blocking findings

1. `scripts/agent-cap-guard.sh:34` (the `ticket` entry of the deny list) together with `scripts/agent-cap-guard.sh:9-10` - invariant (Rules agree across agents) / contract - The hook denies every `ticket` launch over the cap, and it has only `subagent_type` to go on. That includes the `code-factory:ticket` launch that routes a debugger CONFIRMED (`pipelines/debug.md:28`). `commands/manage.md:244` calls that launch "that return's routing", and `commands/manage.md:249-253` says the cap is never checked between an agent's return and its routing, because ending there is unsafe. The header's claim at `:9-10`, "no ending-unsafe point is cut", is false for this launch, and so is manage.md's new "the checkpoint rules above are unchanged". Here is the concrete loss. The debugger has already set the RCA Status to `confirmed` (`agents/debugger.md:38-40`). The denied pass ends with no ticket, no `Ticket` line in the RCA, and the `debug/<id>` branch not deleted. `scripts/next.sh:174-178` picks an RCA only while it is `investigating` or `waiting` on an answered item, so no later pass resumes it and the confirmed bug is stranded with nothing under Needs you. The precondition is reachable: the debugger launch was checked under the cap (`check debug`), and its return pushes the context over. - Direction: this is a spec decision (see Spec gaps). The code follows the ticket's agent list, and the ticket's two promises cannot both hold: that `ticket` is denied, and that no ending-unsafe point is cut.

## Acceptance criteria

1. Regression test, denied table over the 9 agents with and without the prefix, reason names the context cap, marker written: **pass**. See `tests/acceptance/test_agent_cap_guard.py:56-64`. The base record in implementer-8 shows 18 subtests failing at `:61` with rc 127 because the script is missing. That is the deny assertion failing, not setup.
2. Other agents allowed over the cap, and the test fails on a deny-any-launch implementation: **pass**. See `:66-71`. The record's "case removed" break fails `:70`.
3. Below the cap allowed, cap off (0, unset, stream unset) allowed, exactly at the cap denied: **pass**. See `:73-83`.
4. Fail open on empty or non-JSON stdin, a missing `subagent_type`, an unreadable stream, and an invalid cap: **pass**. See `:91-112`, and `agent-cap-guard.sh:23-31,38-39`.
5. Sub-agent events not counted: **pass**. See `:85-87`. The measurement goes through `pass-context.sh`, which skips any event with a non-null `parent_tool_use_id`.
6. Every session gets a `--settings` value with the hook, also when no other plugin is enabled, and still carries `enabledPlugins`: **pass**. See `scripts/drive-loop.sh:211-217,236` and `tests/acceptance/test_drive_loop.py:750-752`.
7. Driver args carry no hook and keep their base value; the session comparison runs without the hook: **pass**. `driver_args` is still built from `settings_args` (`drive-loop.sh:218-219`). `want` is unchanged (only `:1493` changed), and the `hookleak` break fails `:1488`.
8. Only the named existing assertions changed; `commands.lint` and `commands.acceptance` pass: **pass for the edits and lint**, **unverified for the full `commands.acceptance`**. Only `:751-752` (the session `--settings` pin) and `:1493` (the allowed driver comparison) changed, plus the `PLUGIN_LIST_CASES` comment, all within the Scope rule. I ran lint: it passes, with shellcheck present. The full acceptance suite is acceptance-test's to run; the implementer ran the two affected files (62 tests OK).
9. The docs say the launch hook backs the checkpoints: **pass**. See `commands/manage.md:261-265` and `docs/guide.md:458-460`.
10. No INVARIANTS.md regressions: **fail**. Rules agree across agents is broken, finding 1.

## Invariants touched

- Rules agree across agents: **does not hold** (finding 1). The hook enforces at the debug CONFIRMED routing launch, which manage.md lists as a no-check point.
- Merging stays gated: holds. No `gh pr` call is added.
- Plugin paths stay portable: holds. manage.md uses `${CLAUDE_PLUGIN_ROOT}/scripts/agent-cap-guard.sh`. drive-loop builds the command from `realpath`'d `$plugin_root` (`drive-loop.sh:105`), quoted with `shlex.quote`.
- State upgrades are never skipped: not touched. No REPO.md field, state file, or layout changes.

## Other checks

- Spec checklist: Key surfaces unchanged; nothing from Out of scope implemented (the driver, `run-pass.py`, and `pass-context.sh` are untouched); no invented constants; names fine; no `gh pr` call; plugin paths fine.
- Bug type: the fix lands at the cause the RCA names (the checkpoints had no code counterpart), and the regression record is valid.
- Pre-existing test edits: all covered by the Scope Tests bullet (respec 2).
- Mutation record (implementer-8) checked against `mutation-items.sh` output: every printed item (`test_agent_cap_guard.py` :46, :49, :51, :56/:59/:61-:64, :66/:69/:70/:71, :73-:75, :77/:81-:83, :85/:87, :91/:102/:103, :105/:106, :108/:111/:112; `test_drive_loop.py` :751, :752, :1493) has a row whose failing line is the item's own. Rejected alternatives are covered: deny any launch over the cap, a looser prefix strip, glob and case-insensitive matching. Minor inaccuracy: the `:70` row says "all 13 rows", but the table has 18. The "case removed" break denies every row by construction, so coverage stands.
- Doc claims: the guard header (stdin, stdout, exit always 0, agent set), the drive-loop header sentences (session flags, Pass driver paragraph), manage.md, and guide.md all hold against the code, apart from the "no ending-unsafe point is cut" sentence at `agent-cap-guard.sh:9-10` and manage.md's "the checkpoint rules above are unchanged" (finding 1).
- Conventions: the header follows `scripts/pass-context.sh`. `set -uo pipefail` without `-e` is deliberate, so the hook fails open. The test reuses `ScratchCase` and imports `CAP`, `OLD_MARKER`, `top`, and `sub_agent` from `test_pass_context.py` instead of redefining them, and uses subTest tables for its rows.
- Correctness: `${settings_args[1]:-}` is safe under `set -u` with an empty array. The `|| exit 0` and `&& exit 0` paths all exit 0. A `pass-context.sh` exit 1 or 2 prints nothing, or not `over`, so the hook allows. The deny JSON shape matches PreToolUse `hookSpecificOutput`. No process or resource leaks.
- UI inspection: not run. `commands.preview` is empty and the diff has no browser UI.
- Review bot: REPO.md has no `reviewBot` block, so this step was skipped.
- Review checklist: ran Every diff, Engine prompts, and Scripts. No REPO.md field changed, so no migration is needed. The script has no git commands and no destructive steps.

## Bot reconciliation

None (no review bot configured).

## Non-blocking notes

- `drive-loop.sh:215`: the matcher is `Agent` only. The ticket lists Claude Code's tool name as an unverified assumption. Older CLIs called the tool `Task`, and on those the hook silently never fires. A matcher of `Agent|Task` would cover both.
- `docs/guide.md:142` (the `LOOP` row of the script table) does not list `agent-cap-guard.sh`, which drive-loop now registers. `commands/manage.md:1256` and `:1365` still describe the cap stop as happening only "at a context cap checkpoint" or "at its Context cap checkpoints". Neither says "only", so criterion 9 holds, but a mention would keep them complete.
- `tests/acceptance/test_drive_loop.py:718`: `session_hooks()` builds `"bash " + guard` without `shlex.quote`, unlike production. On a plugin path with shell-special characters the test fails spuriously. It can never pass falsely.

## Coverage

Files reviewed: `scripts/agent-cap-guard.sh`, `scripts/drive-loop.sh` (diff plus surrounding settings and `run_claude`/`run_driver` code), `commands/manage.md` (Context cap checkpoints, Driver handoff routing and retirement, Final summary, Batch gate step 1), `docs/guide.md`, `tests/acceptance/test_agent_cap_guard.py`, and `tests/acceptance/test_drive_loop.py` (diff). Context read: `scripts/pass-context.sh`, `pipelines/debug.md`, `agents/debugger.md`, `scripts/next.sh` RCA pick. Not done: the full `commands.acceptance` run (acceptance-test's), and live Claude Code hook behavior (the ticket's unverified assumptions).

## Spec gaps

- Scope (agent set) contradicts Scope ("no ending-unsafe point is cut") and `commands/manage.md:244,249-253`. `ticket` is in the deny set, but the debug CONFIRMED `ticket` launch is a no-check routing point. Denying it strands a `confirmed` RCA, because `next.sh` never picks one again. The spec must decide one of three options: (a) drop `ticket` from the hook's deny set, so ticket-stage launches rest on the manager's `check ticket-stage` alone; (b) keep it, and make a `confirmed` RCA with no `Ticket` line resumable, with `next.sh` picking it and `debug.md` routing Confirmed on resume (a scope addition); or (c) another way to tell the two `ticket` launches apart. The ticket agent or spec-gate decides, with the owner only if (b)'s scope growth needs approval. The same decision should sweep the other eight agents for launches that route a return and whose ending would leave state no pass resumes.

## Verdict
verdict: NEEDS_SPEC
tip: e5ac205e615f2d29036261ec6d518a7cd0c2b5a1
