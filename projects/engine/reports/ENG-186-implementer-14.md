# ENG-186 implementer report 14

- Ticket: ENG-186. Branch: `eng-186-enforce-context-cap-with-agent-hook`. Tip: `d2ed43d84ee9395d7dd43a16f1e0c547eea35331`.
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-186-enforce-context-cap-with-agent-hook`.
- State found: the interrupted pass had already committed the Re-spec 3 work (`2cf207d`: ticket out of the deny set, debug CONFIRMED cleanup moved before spec-gate, manage.md paragraph, test tables). The branch had no `origin/<branch>` ref, so no own-commit check applied. `checkout.sh task` reused the checkout without moving it; `origin/main` had moved on, so I rebased the three branch commits onto `origin/main` (`5a52799`) with no conflicts. This pass added no new commit beyond that rebase; I verified the work against Scope and Acceptance and re-ran all checks.

## Files touched (diff vs origin/main)

- `scripts/agent-cap-guard.sh` (new): PreToolUse hook; deny set implementer, review, acceptance-test, spec-gate, designer, planner, docs, debugger (prefix optional); measures through `pass-context.sh check gate`; fails open.
- `scripts/drive-loop.sh`: `run_claude` always passes `--settings` carrying the hook plus `enabledPlugins`; `driver_args` unchanged; header comment sentences updated.
- `commands/manage.md`: Context cap checkpoints paragraph on the launch hook (may deny where the manager makes no check; ticket launches never denied).
- `docs/guide.md`: context cap paragraph states the launch hook backs the checkpoints.
- `pipelines/debug.md`: CONFIRMED cleanup (branch delete, checkout remove, RCA `Ticket` line) now precedes the spec-gate launch.
- `tests/acceptance/test_agent_cap_guard.py` (new): 8 tests.
- `tests/acceptance/test_drive_loop.py`: session `--settings` expectations, `PLUGIN_LIST_CASES` comment, `without_hook` helper.

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p test_agent_cap_guard.py`: 8 pass.
- `... -p test_drive_loop.py`: 62 pass (after the rebase).
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 147 run, OK, 56 skipped (no discord.py).
- Invariants encoded: deny by agent name only (not any launch); ticket never denied; prefix optional; at the cap denied, below allowed; cap off or stream unset allows; sub-agent events not counted; fail open on bad stdin, missing field, unreadable stream, invalid cap; `.cap` marker written on deny only; session `--settings` holds hook and `enabledPlugins`; driver args carry no hook.
- Acceptance specs added or edited: `tests/acceptance/test_agent_cap_guard.py`, command above, 8 OK. No `commands.acceptanceSetup` set.

## Pre-existing tests edited

- `test_drive_loop.py:SessionLaunchTest.test_session_flags_and_env`: `--settings` is now always present; asserts `enabledPlugins` (or absent) and `hooks == session_hooks()`. Allowed by Scope Tests bullet.
- `test_drive_loop.py:PLUGIN_LIST_CASES` comment: None column now reads "the session's --settings holds only the hook, the driver gets no --settings". Allowed by Scope.
- `test_drive_loop.py:PassDriverTest.test_driver_env_and_claude_args`: `want` unchanged; `assertEqual(args, argv)` became `assertEqual(args, without_hook(argv))`. Allowed by respec 2.

## Doc claims

- manage.md: "denies an `Agent` launch of implementer, review, acceptance-test, spec-gate, designer, planner, docs, or debugger while the context is over the cap" - `agent-cap-guard.sh` case list. "so ticket launches are never denied" - ticket is not in that case list.
- guide.md: "A launch hook backs those checkpoints: it denies the launch of an agent that starts a new unit of work (implementer, review, and the like) while the context is over the cap." - same case list.
- drive-loop.sh header: "the agent-cap-guard.sh PreToolUse hook registered for the Agent tool, both through one --settings value" - `session_settings` and `run_claude`; driver sentence "plus its --settings flag when another plugin is enabled, holding only the map that disables it, never the hook" - `driver_args` built from `settings_args`.

## Pinned outputs

None.

## Bug ticket evidence

- Regression: `test_agent_cap_guard.py` (all tests). Base `5a52799`: `git ls-tree origin/main scripts/agent-cap-guard.sh` is empty, so every test fails there (script missing). Not run in a `regress-` scratch; the failure is the missing file, established by the ls-tree.
- Debug.md prose (Scope respec 3, scenario): base `5a52799` `pipelines/debug.md` CONFIRMED reads "add the standalone row (...) and spec-gate as usual. Delete the diagnostic branch (...) and write the ticket path into the RCA's `Ticket` line." Changed prose: "Before the spec-gate launch, delete the diagnostic branch (...) and write the ticket path into the RCA's `Ticket` line. ... Log `debug: <id> confirmed -> <ticket>`, then spec-gate as usual."

## Mutation checks

`mutation-items.sh` line: `at d2ed43d84ee9395d7dd43a16f1e0c547eea35331 5a37328f0108ecd9` (re-run at the final tip: same hash). Breaks ran in the `mutate-eng186` scratch; no provisioning needed (stdlib only). `tree-record.sh` of the task checkout before and after: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, empty status listing both times, match.

| Item (test file:line) | Break | Failing line |
|---|---|---|
| cap_guard:61-64 deny table | no prefix strip (guard `removeprefix` dropped; the rejected-by-name alternative) | cap_guard:61 |
| cap_guard:61 rows | drop `docs`, drop `debugger` from case list | cap_guard:61 |
| cap_guard:62 | reason text `terminal condition context cap` changed | cap_guard:62 |
| cap_guard:63 | reason `log cap: context` text changed | cap_guard:63 |
| cap_guard:64 | `pass-context.sh` marker write removed | cap_guard:64 |
| cap_guard:70 allowed table (rejected alternative: deny any launch over cap) | guard `*) exit 0` replaced by `*) ;;` | cap_guard:70 |
| cap_guard:70 ticket row | `ticket` added to deny set | cap_guard:70 |
| cap_guard:71 marker untouched | covered by the same breaks (denial writes marker) | cap_guard:71 |
| cap_guard:74 at cap denied | `tokens < cap` to `tokens <= cap` | cap_guard:74 |
| cap_guard:75 below allowed | `tokens < cap` to `tokens < cap - 1` | cap_guard:75 |
| cap_guard:82 rows cap 0, cap unset | cap-0 off test removed | cap_guard:82 |
| cap_guard:82 stream unset row | stream defaults to `../drive.out` | cap_guard:82 |
| cap_guard:83 | same breaks, marker overwritten | cap_guard:83 |
| cap_guard:87 sub-agent | sub-agent filter removed | cap_guard:87 |
| cap_guard:103 rows | missing agent defaults to implementer | cap_guard:103 |
| cap_guard:106 | pass-context error treated as over | cap_guard:106 |
| cap_guard:112 | pass-context error treated as over | cap_guard:112 |
| drive_loop:1019 | `settings = {}` (enabledPlugins dropped) | drive_loop:1019 |
| drive_loop:1020 | `settings["hooks"]` renamed | drive_loop:1020 |
| drive_loop:1761 | session gets an extra settings key the driver lacks | drive_loop:1761 |

Sibling break for the want assertion (driver args get the hook) fails at `drive_loop:1756`, which is pre-existing and unchanged. The rows of cap_guard:46, 49, 51 are shared helpers exercised by every row above (46 fails in allow rows, 50/51 in deny rows).

## Codegen, build, lint

No codegen or build. Lint: `bash -n` on `scripts/*.sh migrations/*.sh`, `py_compile` on `bot/*.py scripts/*.py tests/acceptance/*.py`, `shellcheck -S warning scripts/*.sh migrations/*.sh`: clean.

## Invariant check

Rules agree across agents: manage.md, guide.md, the hook header, and debug.md all say ticket is not denied and the hook may deny between a return and its routing. Merging stays gated: no gh pr step added. Plugin paths: manage.md uses `${CLAUDE_PLUGIN_ROOT}`.

## Unverified assumptions added

None beyond the ticket's field (tests fake Claude Code's hook dispatch by running the script with stdin).

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: d2ed43d84ee9395d7dd43a16f1e0c547eea35331
