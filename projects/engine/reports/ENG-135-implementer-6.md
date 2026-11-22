# ENG-135 implementer report 6

- Ticket: ENG-135 (Feature, risk high), first implementation pass (no Rework section).
- Branch: `eng-135-loop-start-discovery-drained`, base `origin/main` `ecfbf536` (ENG-131, ENG-133 merged).
- Tip: `bd353df` (one commit).
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-135-loop-start-discovery-drained`
  (new checkout, so there was no pre-call record or own-commit check).

## Files touched

- `scripts/drive-loop.sh`: `factory` var; `discover_at_start` (discovery flock on fd 8, due check, discover session, log lines, noplugin stop); yield check before discovery; `passes` guard on the pass loop and on the pass-cap line; pre-pass `CODE_FACTORY_DRIVE_PASS=1 next.sh`; `drained` handled like `wait`; header comment.
- `scripts/next.sh`: env guard around `discovery.sh due`; one untagged count (a `- ` bullet with no known tag anywhere on it); `slots` and `movers()` shared by the lean `drained` test and the `wait` test; lean prints `run` with `pass for ...` when a mover holds; header comment.
- `scripts/pass-context.sh`: `discovery` unit removed from the header table, the usage line, and the case.
- `commands/manage.md`: Files cap checkpoints (discovery unit dropped), Lean Picks, Mode `next` rule 4, Mode `drive` table `discover` row, Fresh-session loop (no-session picks, loop-start discovery, the session's env).
- `pipelines/discovery.md`: Mode `discover` intro and step 3 retry sentence.
- `docs/guide.md`: flow diagram edge `LOOP -> DISC`, files table `LOOP` and `NEXT` rows, discovery paragraph, drive-loop paragraph, Lean paragraph.
- `CHANGELOG.md`: one Unreleased entry.
- `tests/acceptance/test_next.py`, `tests/acceptance/test_drive_loop.py`, `tests/acceptance/test_pass_context.py`: below.

## Tests

Single-file commands (from `tests/acceptance`, each under `timeout`):
`timeout 590 python3 -m unittest test_drive_loop test_next test_pass_context` -> 96 tests OK.
Also `test_allow_coverage` OK. `commands.unit` (`python3 -m unittest discover -s bot/tests`): 114 OK, 37 skipped (discord.py absent, per Tooling gaps).

New tests and the invariants they encode:

- `test_next.py`
  - `test_drive_pass_env_skips_only_under_1` (table): rule 4 is skipped only for env value exactly `1`, plain and lean; unset, `0`, `true` keep `discover`.
  - `test_drive_pass_env_runs_no_due_check` (table): with the env, `discovery.sh due` is not run (gh stub records no `issue list`); without it, it is.
  - `test_lean_drains_only_when_nothing_a_pass_can_act_on_remains` (table, 8 rows): each mover alone gives `run`/`no` with its `why:`; free `0` and a missing QUESTIONS.md are no slot; `none` and a positive free are a slot; two movers are joined by `; `.
  - `test_untagged_means_no_known_tag_anywhere_on_the_bullet` (table, 4 rows): lean and `wait` use one rule.
- `test_drive_loop.py`, new class `DiscoveryTest`:
  - `test_due_scanners_run_in_one_discover_session_before_pass_1` (plain and `--lean`): prompts, `discovery: ok due=docs,standalone total=0.25 session=s0 cost=0.25 ...` before `pass 1:`, cost in pass 1 `total=` and the loop total.
  - `test_not_due_runs_no_discover_session`.
  - `test_discover_session_env_lock_owner_and_flock_window`: discover call env `CODE_FACTORY_DRIVE_PASS=1`, same non-empty lock owner as pass 1, no open descriptor on the lock file, flock held during discover and free during pass 1, free after the loop, manager lock free.
  - `test_lock_and_due_failures_skip_discovery_and_run_the_passes` (table: lock held by the test with the factory-dir key, lock path a directory, `due` exit 2 via a missing REPO.md): line, no discover call, pass runs, dir kept, manager lock free.
  - `test_discover_session_is_not_a_pass` (table: MAX 1, changed discovery then unchanged pass 1, failed discovery then failed pass 1).
  - `test_discover_session_cap_and_extras` (table: marker not read, peak at cap issue, foreign plugin issue).
  - `test_noplugin_discover_session_stops_the_loop`, `test_error_discover_session_goes_on_to_pass_1_without_a_wait`, `test_live_yield_request_at_start_runs_nothing`, `test_bot_start_runs_discovery_once`, `test_second_start_while_a_loop_runs_makes_no_discover_call`.
- `LeanLoopTest.test_lean_loop_with_an_answered_item_runs_a_pass` (new).
- Stub: records `lock_owner`, `dlock_fds` (its own open fds on the discovery lock file via `/proc/self/fd`), `dlock_free` (a fresh open of the lock file can take a non-blocking flock); step flags `noplugin` (init without `code-factory:manage`) and `linger` (leaves a 3 s `sleep` holding every inherited descriptor). Kept outside the `env` dict so `SessionLaunchTest`'s exact `env` assertion is unchanged.

## Pre-existing tests edited

- `test_drive_loop.py:LeanLoopTest.test_lean_loop_stops_after_one_unchanged_pass` renamed `test_lean_loop_on_a_drained_pick_runs_no_pass`; it now asserts the `pass 1 not run: next.sh pick drained (lean: no low-risk work` line, no pass line, and no claude session. Allowed by Scope item 7 (the behavior this ticket changes). `LeanLoopTest.run_loop` stores the scratch on `self.s` and writes an answered board item when `self.answered`; `test_plain_loop_reruns_the_forced_debug_pick` keeps its assertions.
- `test_drive_loop.py` helpers: `DriveLoopTest.drive`/`start` take `due=()`; `discovery_off(s, due=())` turns the named scanners on and returns when REPO.md is absent. Existing callers pass nothing, so every existing case still runs with every scanner off (now logging `discovery: not due`). No assertion changed.
- `test_next.py` helpers `pick(env=None)` and `lean(env=None)`; no assertion changed.
- `test_pass_context.py`: `discovery` moved from `UNITS` to `REJECTED` (Scope item 7). `PromptCallTest` unchanged.

## Doc claims (added or changed)

- `scripts/next.sh` header: "a missing QUESTIONS.md is no free slot" -> `slots` is false for `free` "" (board.py `free` fails without the file). "it is untagged when no known tag ... appears anywhere on it" -> `untagged += 1` in the `elif line.startswith("- ")` branch after `TAG.search`. The `drained`/`run` sentence -> `if lean and movers(): out("run", ...)`. "Env CODE_FACTORY_DRIVE_PASS=1 ... does not run `discovery.sh due`, so it never picks `discover`. Any other value, or unset, keeps that rule" -> `if [[ ${CODE_FACTORY_DRIVE_PASS-} != 1 ]]` around the due call; `due_rc` stays 1.
- `scripts/drive-loop.sh` header: "the loop never exports it" -> only `run_claude` and the next.sh call set it as prefixes. "Before each pass the loop runs CODE_FACTORY_DRIVE_PASS=1 next.sh" -> pre-pass line. The `wait`/`drained` sentence -> `[[ $pick_line == wait || $pick_line == drained ]]`. The loop-start discovery paragraph -> `discover_at_start` and the yield check before it (fd 8 opened `>>`, `flock -n -E 75 8`, `exec 8>&-` at the function end on every path, `8>&-` on the `run_claude` call, `$state/discovery-<sha1(factory)[:16]>.lock`, `factory=$(dirname "$(dirname "$project")")` of the realpath'd project). "counts toward no pass cap, retry, or fingerprint" -> discovery sets none of `n`, `failed`, `before`. "queues a pass for the next start" -> `touch "$rerun"`.
- Function comment `discover_at_start`: "Sets passes=no when the session did not load the plugin" -> `passes=no` only in the noplugin branch. "flock -E tells a held lock (75) from any other failure" -> `lrc == 75` branch. "Before discovery, so a waiting interactive session does not also wait out a scan" -> yield check placed before `discover_at_start`.
- `commands/manage.md`, `pipelines/discovery.md`, `docs/guide.md`, `CHANGELOG.md` sentences are the diffs above (Lean Picks, rule 4, `discover` row, Fresh-session loop, discovery intro and step 3, guide flow/table/paragraphs); each restates the script behavior cited above. "Each pass, and the discovery session, runs with `CODE_FACTORY_DRIVE_PASS=1`" -> both go through `run_claude`.

## Pinned outputs

None pinned from an engine.

## Mutation checks

Run in scratch `mutate-ENG-135` (`checkout.sh scratch ... mutate-ENG-135 eng-135-... eng-135-...`), driven by a script that applied one break, ran the named tests from `tests/acceptance`, then `git checkout -- <file>` and `git diff --exit-code` (every reset reported clean). Provisioning: none needed (stdlib python, bash; `codegen` and `acceptanceSetup` empty). The test file changed twice during the checks (stub `linger`, assertion order); each version was copied into the scratch and committed there before rerunning the affected breaks. Task checkout record before and after: status empty, `git diff --binary HEAD | git hash-object --stdin` = `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` both times. Scratch removed.

next.sh (`scripts/next.sh`):
- N1 env guard `-z` (any non-empty skips): rows `0`, `true` failed (`('run','yes') != ('discover','yes')`). Rejected alternative for "exactly 1".
- N2 env ignored (base behavior): rows `1` plain and lean failed; due-call row `1` failed (`1 != 0`); `test_bot_start_runs_discovery_once` failed.
- N2b due still run under env, rule 4 suppressed afterwards (alternative to "does not run due"): due-call row `1` failed only.
- N2c due never run: rows unset/`0`/`true` and due-call unset row failed.
- N3 answered dropped: `answered board item` row and `test_lean_loop_with_an_answered_item_runs_a_pass` failed. N3b names all board items: why assertion failed (`answered Q1, Q2`).
- N4 openPRs dropped: `open PRs`, combined rows. N5 untagged dropped: `free slot 1`, `no cap`, combined rows.
- N6 free 0 counted (`>= 0`): `free slot 0` row. N7 empty free counted: `no QUESTIONS.md` row. N8 `none` not a slot: `no cap` row. N9 positive free not a slot: `free slot 1` row.
- N10 join `, `: combined row why. N11 forced yes: every `run` row on `forced`. N12 lean never runs for movers (base): 5 run rows and the lean loop answered test. N13 movers always non-empty: `nothing`, `free slot 0`, `no QUESTIONS.md` rows.
- N14 base leading-paren regex for both checks: all 4 untagged rows. N15 base regex in `wait` only: the 2 plain rows. N16 base regex in lean only: the 2 lean rows.

drive-loop.sh (`scripts/drive-loop.sh`):
- D1 discover prompt takes `lean`: lean subtest prompts. D2 no discovery: every DiscoveryTest except yield and second-start failed.
- D3 due joined by space; D4 cost not added: discovery line regex. D5 discovery line printed after the passes: `assertLess` (`3 not less than 2`).
- D6 not-due line dropped: not-due test.
- D7 loop exports `CODE_FACTORY_DRIVE_PASS=1`: `assert_lock_free` (`HELD drive ...`) in the window, noplugin, and all three skip rows.
- D8 discover under another lock owner: owner equality. D37 discover launched outside `run_claude`: `None != '1'` (DRIVE_PASS). D38 lock owner not exported: `assertTrue(lock_owner)`.
- D9 flock released before the session: `(True, True) != (False, True)`. D10 flock kept into the passes: `(False, False) != (False, True)`. D11 session inherits the fd: `dlock_fds` `1 != 0`.
- D12 key from the project dir (rejected alternative): held-lock and dir rows failed (a discover session ran). D13 busy logged as unusable: held row. D14 open failure logged as busy: dir row. D15 unusable path removed: dir row `isdir`. D16 due error treated as not due: due-exit-2 row.
- D17 discovery takes a pass from the budget: MAX 1 row. D18 fingerprint taken before discovery: changed-discovery row. D19 failed discovery counted in `failed`: failed row.
- D20 discovery marker read and logged: marker row `cap_lines`. D21 marker not cleared by `run_claude`: marker row (exit code). D22 peak issue dropped, D23 `>` instead of `>=`: peak row. D24 extras dropped: plugin row.
- D25 noplugin goes on to passes: exit code. D26 rerun not touched: rerun assertion. D27 status 0: prompts (the loop re-execs and discovers again). D28 skip passes by `max=0` instead of a flag: stopped lines (`stopped at the 0-pass cap`). D29 stop line dropped: stopped lines.
- D31 error discover sleeps the retry wait: elapsed `6.59 not less than 6`.
- D32 no yield check before discovery: `calls == []`. D33 pre-pass next.sh without env: bot test exit code (forced `discover` skip, then stop). D34 discover call before the loop flock: both second-start rows. D35 `drained` runs a pass (base): lean drained test. D36 busy from-answer start queues no rerun: second-start row.

pass-context.sh / manage.md:
- P1 `discovery` back in the unit case: rejected-name test, all four envs plus the marker assertion. P2 `check discovery` re-added to manage.md: `PromptCallTest` `(2, '') != (0, 'off\n')`.

Masked assertions (a break makes them false, but an earlier assertion in the same test fails first): the after-loop discovery-lock-free check in the window test (D11 with the `linger` child), the `changed_values` check in the cap table (D21), and `len(out) == 1` in the noplugin test (D27). D30 (open the lock fd before the renewer) survived and is not a real defect: the function reopens fd 8, so the renewer holds an unlocked description. I dropped the after-loop lock-free check from the noplugin test because no break could fail it.

## Codegen, build, lint

- codegen, build: not set in REPO.md.
- lint (`commands.lint`, through run.sh): pass, shellcheck included.
- No acceptance spec was skipped.

## Invariant check

- Merging stays gated: no new `gh pr` call; the loop-start session runs `manage discover`, which opens, un-drafts, and merges nothing.
- Rules agree across agents: manage.md rule 4, Lean, the `drive` table, Files, Fresh-session loop, pipelines/discovery.md, pass-context.sh, and the guide all say the same thing about who schedules discovery, when the loop starts no session, and which units have a cap checkpoint. A grep of `agents/`, `pipelines/`, `references/`, and `README.md` for `drained`, `pick: wait`, `discovery.sh due`, `check discovery`, and `scanner group` found no other statements.
- Plugin paths stay portable: no new path in prompts.
- No owner answer is lost (adjacent): `drained` now requires no answered item, no open PR, and no untagged item with a free slot. A noplugin discover session touches `$rerun`.
- State upgrades: none needed. The new lock file is in the per-user state dir, outside the factory state dir.
- LESSONS per-user state rule: the lock lives under `${XDG_STATE_HOME:-$HOME/.local/state}/code-factory`.

## Unverified assumptions added

None. The test stub fakes the two the ticket already lists (the discover session and its `init`). `flock -E` and the fd handling are exercised for real.

## Out-of-scope findings

- `scripts/drive-loop.sh` `run_claude` (and the pass loop) passes the loop flock descriptor 9 to every claude session. Any process a session leaves running keeps the project's loop flock after the loop exits, so the next start (including the queued-answer `exec` restart) fails with "loop already running". I saw this during mutation D27: the stub's lingering child held fd 9 and the re-exec'd loop could not take its flock. The renewer subshell closes 9 for this reason, but sessions do not. A fix would add `9>&-` on the `"$claude"` call in `run_claude`, which is ENG-133's code.

## Status

`needs_review`
