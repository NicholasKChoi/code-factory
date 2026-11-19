# ENG-100 implementer report 5

- Ticket: ENG-100 (control.py file and drive, shared intake state paths)
- Branch: `eng-100-control-py`, tip `a46bb91c55e07d15f87c452c57cf78a25d344a4d`, base `origin/main` (927ac14)
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-100-control-py` (created fresh; no own-commit check needed)
- Status: **needs_review**

## Files touched

- `scripts/control.py` (new, 180 lines): argparse CLI `file`/`drive`, project validation, `holder_summary`, `fit` reply cap, request write, bot-serves rule, exit-4 reply.
- `bot/intake.py`: `SOURCES`, `OWNER_VIA`, `ALIVE_STALE`; `bullet`/`add` take `source`; per-bullet duplicate rule; `drive_on_answer`, `state_dir`, `drive_request_path`, `alive_path`; module docstring.
- `bot/tests/test_intake.py`: source label, cross-source duplicate, extended text / other tag, two held-lock tests, `drive_on_answer`, `state_dir` set/empty/unset, `drive_request_path` key.
- `scripts/allow.sh`: rule `Bash(python3 $scripts/control.py *)`; header list names `control`.
- `tests/acceptance/test_allow_coverage.py`: one assertion for the `control.py` rule.
- `tests/acceptance/test_control.py` (new): 19 tests over every exit of `file` and `drive`.
- `CHANGELOG.md`: two Unreleased entries.

## Tests run

- `python3 -m unittest discover -s bot/tests` (commands.unit): 91 run, OK, 21 skipped (discord.py not installed locally; test_discord skips, as REPO.md notes).
- `cd tests/acceptance && timeout 300 python3 -m unittest test_control test_allow_coverage`: 34 run, OK. Single-file runs of the two acceptance spec files I added or edited (no acceptanceSetup). The whole `commands.acceptance` suite was not run (acceptance-test's).
- Invariants encoded: drive reads the lock before it writes, and an interactive holder means no write; request content is exactly two lines; the request key and alive match use realpath; the bot-serves rule needs freshness and an exact line match; usage errors exit before any state read; duplicates compare whole tag+text per bullet, whatever the source; `add` reads and writes only under `board.locked`; the reply cap cuts only the echoed text.

## Pre-existing tests edited

- `tests/acceptance/test_allow_coverage.py:test_rules_parse_for_every_bash_and_python_rule`: added one `assertIn` for `control.py`. The ticket Scope names this change. No existing assertion changed. Existing `test_intake.py` tests are unchanged.

## Doc claims

- `scripts/control.py` module docstring: usage lines (match `parser()`); "file appends a tagged bullet ... and, when PROJECT.md sets `driveOnAnswer: true`, also leaves a drive request" (`file_item`); "drive checks the manager lock, then leaves a drive request" (`drive`: `lock_holder` then `write_request`); "A request is a file in the per-user state dir, left for the question bot to start drive-loop.sh --from-answer from" (states intent; no consumer exists yet, which the CHANGELOG says); "A bot serves a project when its bot.alive heartbeat there is fresh and lists the resolved project dir" (`served`); "Neither action commits" (no git call in the file); "stdout is one reply of at most 1900 characters" (`fit` with `CAP`, which counts print's newline; see Out-of-scope note on a long project path); "stderr carries the reason for exits 1 and 2" (`main` `Failed` handler; argparse `p.error`); the exit-code table matches `file_item`, `drive`, and `main`.
- `fit` docstring: "The reply head + text + tail, with text cut to end in … so the reply fits CAP." (`fit`)
- `holder_summary`: "A lock.sh status line in the format lock.sh prints after HELD." (same format string as `lock.sh` `summary()`, `%r` phase; the test compares against real `lock.sh` output)
- `served`: "The bot-serves rule: bot.alive is fresh and lists the resolved project dir." (`served`; `main` passes the realpath)
- `waiting`: "The exit-4 reply's fixed tail: how to get the waiting request started."
- `bot/intake.py` module docstring: "Used by the Discord slash commands (/bug, /chore, /docs) and scripts/control.py"; "labeled with where the owner filed it" (`bullet` source).
- `add` docstring: "returns the line written, or None when a bullet with the same tag and text, from any source, is already there." (`add` partition on `OWNER_VIA`)
- `state_dir`: "The per-user state dir lock.sh and drive-loop.sh use; created when missing." (both use `${XDG_STATE_HOME:-$HOME/.local/state}/code-factory`. Python also expands a `~` inside `XDG_STATE_HOME`, as Scope's "expanded" asks; bash would not.)
- `drive_request_path`: "Keyed like drive-loop.sh's own files, so both name one project the same way." (`drive-loop.sh:51` hashes the realpath'd `$project`, first 16 hex characters)
- `allow.sh` header now lists `control` among the always-allowed scripts (rules array).
- CHANGELOG: both entries checked against the whole branch diff. "nothing reads requests or writes the heartbeat until the bot is updated" holds because `bot/run.py` is untouched.

## Pinned outputs

None. The ticket pins no engine-returned values.

## Mutation checks

Each break was applied by a driver that rewrote one file, ran the named tests, and restored the original content in a `finally`. After the last round, `grep` confirmed the restored lines, and the full runs above passed on the committed code. Results (break -> failing check):

control.py
- `drive` refusal condition -> `if False` -> interactive test `0 != 3`; long-phase test `4 != 3`.
- `write_request` moved before `lock_holder` -> interactive test `request() is not None`.
- `phase %r` -> `'%s'` -> interactive test stdout != lock.sh HELD summary.
- refuse when kind != drive -> row "live lock without kind" `3 != 0`.
- lock.sh `live()` ignores the lease -> row "lapsed interactive lease" `3 != 0` (the row runs through lock.sh's lease check).
- drive-holder branch never taken -> row "live drive holder" `'one more pass' not found`; summary dropped from that reply -> same row, holder summary not found.
- staleness dropped -> serves rows "stale" (drive and file) `0 != 4`; project match -> `return True` -> rows "fresh, other projects only" `0 != 4`; missing alive counts as served -> rows "missing" `0 != 4`; `served` always False -> rows "fresh and listing" plus every non-refusing-lock row, the symlink test, and file "served" `4 != 0`.
- `file` skips the request write -> every file serves row and both file-drive rows (request None).
- extra key in the request -> regex rows; `source=` hard-coded -> every `endswith("source=Discord\n")` check.
- no realpath -> symlink test `4 != 0`; request written under another path -> symlink test glob mismatch.
- project check removed -> all 6 not-a-project rows; message changed -> all 6 on the `not a project dir:` assertion; subcommand run before the project check -> all rows on the state-dir or BACKLOG assertion (file "a file" row: `1 != 2`).
- empty-summary check removed -> rows "missing summary" and "whitespace summary" `1 != 2`; same check moved after a filing -> those rows on the state-dir assertion; kind choices removed -> "unknown kind"; source choices removed -> "bad source" and "bad drive source"; `status` subparser added -> "status" row.
- default source Discord -> file-without-opt-in BACKLOG regex; `add` called without `source` -> same.
- opt-in forced on -> file-without-opt-in `4 != 0`; forced off -> both file-drive rows; request written without opt-in -> `request() is not None`; bullet not echoed -> last-line assertion and the long-summary `endswith("w…")`.
- exit-5 echo includes the owner suffix -> `'owner via' unexpectedly found`; echo empty -> `'- (standalone bug) fix x' not found`; request written on a duplicate -> `request() is not None`.
- cap removed -> long tests `3102/3566/3090 not <= 1900`; cap ignoring print's newline -> `1901 not <= 1900`; whole reply cut from the end -> long-summary "waiting" row loses the `drive-loop.sh` line and the "filed" row loses `A drive starts...`; cut char not `…` -> `endswith("p…")` / `endswith("w…")`.
- temp file not unlinked -> dir-request test lists `.drive-request-*`; path dropped from the error -> path not in stderr; OSError swallowed -> `4 != 1`.
- write through a symlink instead of os.replace -> `islink` still true; target written then replaced -> target content `'x' != 'keep\n'`; existing request kept -> `endswith("source=session\n")`.
- lock.sh non-zero ignored -> stderr lacks `lock.sh status`; error printed to stdout -> same; exit 2 instead of 1 -> the three exit-1 tests.
- bot-start line always shown -> row board=False; never shown -> row board=True, file not-served row, long-summary waiting row; drive-loop fallback dropped -> row board=False.
- BACKLOG OSError swallowed -> `0 != 1`; step name dropped -> `'BACKLOG.md' not found`; request written before the BACKLOG write -> `request() is not None`.

intake.py (acceptance)
- substring duplicate test -> extending-text row `5 != 0`; Discord-only split (the old rule) -> both source orders `4 != 5`; duplicate rewrites the file -> byte-identical check; tag ignored -> docs row `5 != 0`; append drops earlier items -> line count `2 != 5`.
- `add` without `board.locked` -> both concurrent tests `TimeoutExpired not raised` (the test holds the lock while the subprocesses start); duplicate check removed -> same-item test `[0, 0] != [0, 5]`; append drops earlier items -> distinct-items test count `0 != 1`.

intake.py (unit)
- source ignored in bullet / default session in bullet / default session in add / add drops source -> each fails `test_bullet_and_add_write_the_source_label_defaulting_to_discord` on its own assertion.
- Discord-only split -> both orders (`is not None`); duplicate rewrites -> file-unchanged check; substring -> extended row `unexpectedly None`; tag ignored -> other-tag `unexpectedly None`; append drops -> `2 != 5`.
- no lock -> both held tests `is_alive` False; read before the lock -> other-item test (lost bullet) and same-item test (`is not None`); write before the lock -> in-window `'# Backlog\nearly\n' != '# Backlog\n'`.
- drive_on_answer value ignored -> `True is not false`; missing file true -> first assertion; always false -> `False is not true`.
- state_dir: empty XDG kept -> row "empty"; XDG ignored -> row "set"; wrong default -> rows "empty" and "unset"; makedirs dropped -> isdir in all rows; no expanduser -> rows "empty" and "unset"; alive name -> alive_path in all rows.
- request key: no realpath -> symlink assertion; 12-character key -> sha1 comparison.

allow.sh: rule dropped -> `KeyError: 'control.py'` in `test_rules_parse_for_every_bash_and_python_rule`.

Deleted as dead (no break could fail them): a temp-file check in the interactive refusal test, a request regex after the symlink replace, an `exists(state)` check in the lock-failure test, a stdout-empty check on usage errors, and an empty-listdir check on the BACKLOG-dir test. Rows were made independent with a `reset()` per row, and the not-a-project paths moved under `projects/` so the BACKLOG check can fail for the file rows.

The interactive test's `assertIn('phase "alice\'s review"', summary)` checks the test's own setup (lock.sh's format); breaking lock.sh `%r` fails it.

## Codegen, build, lint

- codegen, build: not set in REPO.md.
- lint (`bash -n`, `py_compile` over bot/scripts/tests, `shellcheck -S warning`, shellcheck installed): clean.
- `git diff --stat origin/main`: only the 7 files above; no tool-made changes.

## Invariant check

- Merging stays gated: `control.py` runs only `bash lock.sh status`; no `gh`, no PR action, no git call.
- No owner answer is lost: `intake.add` still reads, checks for duplicates, and replaces BACKLOG.md atomically, all inside one `board.locked(BACKLOG.md)`, and still returns `None` on a duplicate. The unit held-lock tests pin this. `bot/slash.py` and `bot/run.py` are untouched; `run.drive_on_answer` and `run.STATE_DIR` are unchanged. The duplicate rule now changes for Discord filings too, in the direction the ticket states.
- State upgrades: no REPO.md field, state file, or state-dir layout change (the per-user dir is outside the factory state dir, per design).
- Rules agree across agents / plugin paths: no prompt files touched.

## Unverified assumptions added

None. The ticket already lists the `bot.alive` format and the shared `gettempdir()`. The acceptance concurrency test patches `tempfile.tempdir` to the subprocesses' `TMPDIR`, so the test and the subprocesses lock the same file.

## Out-of-scope findings and notes

- `fit` never cuts the fixed parts. A resolved project path long enough (over about 900 characters, since the exit-4 reply prints it twice) would push an exit-4 reply past 1900 characters. The ticket says fixed parts are never cut, so this was left as is.
- Exit 3 stdout is exactly the holder summary, as Scope states ("stdout is the holder summary"), with no lead sentence. If the session and Discord front ends want a "refused" line, that belongs to the slash or command ticket.
- `state_dir()` expands `~` inside a set `XDG_STATE_HOME`; `lock.sh` and `drive-loop.sh` (bash) do not. The two differ only when `XDG_STATE_HOME` contains a literal `~`.
- A summary word starting with `-` (for example `file bug -x broke`) is an argparse usage error (exit 2). Session commands that pass free text should put `--` before the summary or avoid leading dashes; this belongs to the session-commands ticket.
