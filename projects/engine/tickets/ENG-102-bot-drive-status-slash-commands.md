# ENG-102: Question bot /drive and /status; slash commands run control.py; request consumer and heartbeat

- **Type**: Feature
- **Component**: bot
- **Milestone**: M2
- **Priority**: high
- **Risk**: high
- **Invariants**: No owner answer is lost (`bot/**`: `run.answered_in` and the boot and discovery drives keep starting through `intake.drive_on_answer` with no change in when they start; slash handlers acknowledge by deferring inside Discord's 3-second window)
- **Unverified assumptions**: discord.py 2.4.0 `interaction.response.defer(thinking=True)` followed by `interaction.followup.send(text)` posts one public message in the channel within the interaction token's lifetime, and the tests' `NS` fakes stand in for it; the interaction callback of an `app_commands.command` receives `project` as a keyword with the default `""` when the option is omitted; `asyncio.create_subprocess_exec` plus `kill()` ends a hung child (tests use a stub script); `control.py`'s exit codes and stdout forms are as ENG-100 and ENG-101 define them (the one real-`control.py` case exercises them for real); the bot (systemd user unit) and a session resolve the same state dir from `HOME` and `XDG_STATE_HOME` (tests fake this by setting `XDG_STATE_HOME` for both sides; `run.STATE_DIR`, computed at import and treating an empty `XDG_STATE_HOME` differently from `intake.state_dir()`, is kept only for `drive-loop.log` and thread state, so the request and alive paths never use it); discord.py is not installed in the local sandbox, so these tests skip here and run in CI
- **LOC estimate**: 175 (`bot/slash.py` ~80: `CONTROL`, `run_control`, five commands; `bot/run.py` ~95: `write_alive`, `request_loop`, `start_boot_drives` return, the startup coroutine moved out of `on_ready`, caller moves, deletions; business logic only)
- **Depends on**: ENG-100, ENG-101
- **On merge**: none
- **Source**: M2 design (`design/M2.md` Contracts: Bot heartbeat, `bot/slash.py` changes, `bot/run.py` changes; Behavior rules for `request_loop` sweep, `write_alive`, slash command); criteria M2.1 (`/drive`), M2.2 (`/status`), M2.3 (slash commands share the script); plan `plans/M2-20261118.md` outline C with design questions 6 and 7 adopted

## Context

The owner's phone actions must run the same code as a session: the slash commands become thin callers of `scripts/control.py` (`file`, `drive`, `status`, defined by ENG-100 and ENG-101), and the bot gains the two things a drive request needs on its side: a heartbeat file (`bot.alive`) that tells `control.py` a bot serves the project, and a sweep that takes request files and starts `drive-loop.sh --from-answer` through `run.start_drive`. This is high risk because `bot/**` carries the "No owner answer is lost" invariant, and the order of operations in the sweep (read, remove, then start) and in startup (heartbeat first, boot drives before the first sweep) decides whether a request starts a drive once, twice, or never.

State the bot relies on from the dependencies, as their end state: ENG-100 adds `intake.SOURCES`, `intake.drive_on_answer(project)`, `intake.state_dir()`, `intake.drive_request_path(project)`, `intake.alive_path()`, `intake.ALIVE_STALE`, and `control.py file`/`drive`; ENG-101 adds `control.py status`. `run.drive_on_answer` still exists at the base of this ticket (ENG-100 left it in place); this ticket moves its callers and deletes it.

Design question 6 (adopted): `bot.alive` is written first in `on_ready`, but slash sync, every board's `sync.start`, and the boot drives run before `request_loop` starts and refreshes it, so with many boards or slow Discord calls it can pass `ALIVE_STALE` and `control.py` answers exit 4 for a bot that is still starting. This is accepted: the request waits, the first sweep takes it, and the session's `question-bot.sh start` finds the same board set and only reports `running`. No extra heartbeat task is added.

Design question 7 (adopted): project dirs the loop compares with `booted` and builds request paths from are `os.path.dirname(board)` of the absolute boards, the same unresolved form `start_boot_drives` puts in `booted`. `intake.drive_request_path` resolves `realpath` itself, and `write_alive` writes `realpath`.

## Scope

**`bot/slash.py`** (see design `bot/slash.py` changes):

- `install(client, owner, projects)`: the `on_filed` parameter is removed. It registers `bug`, `chore`, `docs` (each with `summary` and `project`), and `drive` and `status` (each with one optional `project`, the same `pick` autocomplete).
- Add module-level `CONTROL` (path to `scripts/control.py`, resolved from the bot dir like `run.DRIVE`, so tests can point it at a stub) and `run_control(project, *args)` returning `(returncode, stdout, stderr)`: runs `sys.executable CONTROL <project> *args` with `asyncio.create_subprocess_exec` under a 30 s timeout held in a module-level value a test can lower; on timeout the process is killed and then awaited (no zombie left), and the result is `(124, "", "control.py timed out")`.
- Each command: owner check, then `intake.resolve`, each answered with an ephemeral `send_message` on failure, as today and before anything is deferred. Then `await interaction.response.defer(thinking=True)`, then `run_control` (filing commands pass `file <kind> <summary> --source Discord`, `/drive` passes `drive --source Discord`, `/status` passes `status`), then one public `interaction.followup.send` of stdout, or stderr when stdout is empty, cut to 2000 characters. A non-zero exit is shown the same way (a refusal from exit 3 or a duplicate from exit 5 is public). The commands no longer call `intake.add`, never start `drive-loop.sh`, and no longer reply "Already in the backlog." from the bot.
- Update the module docstring: it names `/bug`, `/chore`, `/docs` and says the filing command starts a drive; it must describe all five commands running `control.py` (new in ENG-100).

**`bot/run.py`** (see design `bot/run.py` changes, Behavior rules `request_loop` sweep and `write_alive`):

- `REQUEST_CHECK = 5` (seconds).
- `write_alive(boards)`: writes `intake.alive_path()` with one `realpath` project dir per line (the dirname of each board), deduplicated, atomically (`tempfile.mkstemp` in `intake.state_dir()` then `os.replace`, temp file removed on failure, as `intake.add` does).
- `request_loop(boards, booted, interval=REQUEST_CHECK)`: forever: `write_alive(boards)`, then for each served project dir (`os.path.dirname(board)`, deduplicated, board order): when `intake.drive_request_path(project)` is a regular file, read it (`key=value` lines; unknown keys ignored; unparseable content gives source `unknown`), `os.remove` it, then `start_drive(project, <reason naming the request and its source>, "--from-answer")`; then sleep `interval`. On the first sweep only, a project in `booted` has its request removed with no second start and a log line saying the boot drive covers it; later sweeps ignore `booted`. A request vanishing between check and remove (`FileNotFoundError`) skips that project. A request path that is a directory or unreadable, a `write_alive` failure, or a `start_drive` that raises is `log.exception`'d and the loop continues with the next project and the next sweep; a request already removed before a failed start is dropped, not retried. A project without `driveOnAnswer` still starts (only `file` gates on it). A request for a project this bot does not serve is untouched.
- `start_boot_drives(boards)` returns the set of project dirs it started a drive for (a project whose start raised, or that is not opted in, is not in it).
- Startup wiring: `main` passes `slash.install(client, owner, names)` without `filed`. `on_ready` keeps its "logged in as" log line and the `if router.syncs: return` reconnect guard as its first steps; past the guard its body is one await of a module-level startup coroutine (name left to the implementer) that runs the whole startup sequence in order: `write_alive(boards)`, the slash-command sync (a failure is `log.exception`'d as today and the rest still runs), the per-board syncs (each board's `Sync` built, appended to `router.syncs`, started, and watched, as today), `booted = await start_boot_drives(boards)`, then the discovery-loop task and the `request_loop(boards, booted)` task, both kept referenced. `write_alive` therefore runs after the reconnect guard, once per process: a reconnect skips it, and the running `request_loop` keeps the file fresh. The Discord-bound steps (the slash sync, building and starting a board's `Sync`) reach the coroutine as arguments or callables `on_ready` passes; the coroutine calls `write_alive`, `start_boot_drives`, `discovery_loop`, and `request_loop` through the `run` module's names, so a test can run it with stubs and record the call order.
- Delete `filed` and `run.drive_on_answer`; `answered_in`, `discovery_projects`, and `start_boot_drives` call `intake.drive_on_answer`. Behavior of the answer, discovery, and boot paths is unchanged. Update the module docstring (names `/bug`, `/chore`, `/docs` and a bot that only starts drives at boot and on answers).
- `run.STATE_DIR` stays as it is for `drive-loop.log` and thread state.

**`bot/intake.py`**: only a docstring fix if ENG-100 left it saying the slash commands call it in process; no behavior change.

**Docs**: every statement these changes make untrue:

- `docs/guide.md`: the paragraph "To file work from your phone" (it says `/bug`, `/chore`, `/docs` and that a filing starts a drive itself); it must now name `/drive` (queues a drive, refused while an interactive manager holds the project, one more pass when a drive loop already runs) and `/status`, say all commands run `control.py`, and that a drive starts via a request the bot picks up within seconds. The overview mermaid `SLASH` node lists `/bug /chore /docs` and needs the two new commands. ENG-103 edits the guide's session-command paragraph and the `/code-factory:managers` quick-start block; leave those alone (different paragraphs, so the second merge rebases).
- `README.md`: the Discord sentence near "Set `questionBoard: true` to answer from Discord" gets a mention of the phone commands; do not touch the Quick start command block (ENG-103's).
- `CHANGELOG.md` `## Unreleased`: one entry; reread the whole branch's entry against the final diff.

**Tests**: `bot/tests/test_discord.py`: `SlashTest` (setUp drops `on_filed`; `slash.CONTROL` points at a stub script that records argv and prints a chosen stdout with a chosen exit code; `NS` fakes gain `response.defer` and `followup.send`), plus one case with the real `control.py` against a temp project (it needs a `TASK-GRAPH.md` in that project dir, since `control.py` exits 2 without one, and `SlashTest.setUp`'s project dir has none today); a test of the startup coroutine with every step stubbed; a new `RequestLoopTest` (stub `run.DRIVE` as `BootDriveTest` does, `XDG_STATE_HOME` in a temp dir, a small `interval`, the loop task cancelled in tearDown). Every existing test that pins the old behavior (examples: `SlashTest`'s `on_filed` hook and its "files each kind" assertions, the "Already in the backlog" reply) gets the new expected value; any other test keeps its assertions. `bot/tests/test_intake.py` is unaffected unless a docstring is all that changes.

**Out of scope:** `control.py` and `intake.py` behavior (ENG-100, ENG-101); `commands/file.md`, `commands/drive.md`, `commands/manage.md`, the guide's session paragraph, and the README Quick start block (ENG-103); any `drive-loop.sh`, `lock.sh`, `question-bot.sh` change; an extra heartbeat task; ephemeral `control.py` replies; a `lean` request key; the `board.locked` `TMPDIR` follow-up.

## Diagrams

```mermaid
flowchart LR
  D["Discord /bug /chore /docs /drive /status"] --> S["bot/slash.py"]
  S -->|"subprocess: control.py file, drive, status; stdout reply"| P["scripts/control.py"]
  P -->|"drive, file opted in: write drive-KEY.request"| Q["per-user state dir"]
  RL["bot/run.py request_loop"] -->|"every 5 s: write bot.alive (project dirs)"| A["bot.alive"]
  P -->|"bot serves? read mtime and project line"| A
  RL -->|"sweep: read, remove drive-KEY.request"| Q
  RL -->|"start_drive --from-answer"| DL["drive-loop.sh"]
  OR["on_ready past the reconnect guard: startup coroutine"] -->|"1 write_alive, 2 slash sync, 3 board syncs, 4 boot drives, 5 start with booted set"| RL
```

`request_loop` sweep: read phase (`write_alive`, check the request path) then act (remove the file, then `start_drive`) then record (log line, sleep `interval`); the remove precedes the start so one request starts at most once, at the price of a lost request when the start fails.

## Acceptance criteria

- [ ] `SlashTest`: the registered commands are exactly `bug`, `chore`, `docs`, `drive`, `status`; `drive` and `status` take only `project`. For each command the stub `CONTROL` receives the project dir and the arguments (`file <kind> <summary> --source Discord`, `drive --source Discord`, `status`), and the reply is a single public followup of the stub's stdout. A test fails if a command passes no `--source Discord` or runs the wrong subcommand.
- [ ] A non-owner, and an unknown project (or empty with several projects), get an ephemeral `send_message` and the stub is never run and `defer` is never called; for an allowed call `defer` happens before `CONTROL` runs and the reply is only through `followup.send`. A test fails if the owner check or `intake.resolve` moves after the defer, or if the stub runs for a refused caller.
- [ ] A non-zero stub exit shows its stdout publicly, or its stderr when stdout is empty; a stub that exceeds the lowered timeout is killed and the reply is `control.py timed out`; a reply over 2000 characters is cut to 2000. Each case has a row in one table test.
- [ ] A `/bug` through the bot never starts `drive-loop.sh` itself (the stub `run.DRIVE` is not called) and writes no BACKLOG item itself when `CONTROL` is a stub that writes nothing: the filing and the drive both come from `control.py`. A test fails if the bot calls `intake.add` or `start_drive` on a filing.
- [ ] One `SlashTest` case runs the real `control.py` on a temp project: `/bug` appends the tagged item with `(owner via Discord, ...)` and replies with `control.py`'s stdout; a repeat of the same filing replies with the duplicate message publicly (not an ephemeral bot-side string); `/status` replies with a text whose first line is the project's slug.
- [ ] `RequestLoopTest`: a request file for a served project is read and removed and `start_drive` runs once with `--from-answer`, the logged reason naming the request's `source`; a repeat sweep with no file starts nothing. A test fails if the file is left in place, or the start happens before the remove (check by making `start_drive` assert the file is already gone).
- [ ] `RequestLoopTest`: a request for a project in `booted` is removed on the first sweep with no start; a request written after the first sweep for the same project starts a drive. A request for a project the bot does not serve is left in place and starts nothing. A test fails if `booted` is applied past the first sweep, or an unserved request is removed.
- [ ] `RequestLoopTest`: a request path that is a directory and a `start_drive` that raises each leave the loop running so a second served project's request in the same sweep is still started (the failing project first in board order); with `write_alive` made to raise, every served project's request in that sweep is still started and the next sweep still runs; a request whose `start_drive` raised is gone and not retried on the next sweep. (respec 1) Unparseable request content still starts a drive. A project without `driveOnAnswer` still starts. A request that vanishes between the check and the remove starts nothing. A test fails if one project's error stops the others.
- [ ] Two boards of one project dir, and a board path reached through a symlink, are served once: one start per request, and `write_alive` writes the `realpath` once per project dir; the request path used is `intake.drive_request_path` of the board's dirname. A test fails if a duplicate board starts two drives, or if a symlinked board's request is missed.
- [ ] `write_alive`: the file lists exactly the `realpath` of each served project dir, one per line, replaced atomically (no `.alive`-style temp file left behind), and `intake.alive_path()` follows `XDG_STATE_HOME` set by the test. A test fails if the file holds the unresolved path, or if `control.py`'s bot-serves rule (read for real, with the `drive` subcommand on that project) does not see the project as served while the file is fresh.
- [ ] `start_boot_drives` returns the dirs it started: an opted-in project is in the set; an opted-out project and one whose `start_drive` raised are not; the existing `BootDriveTest` cases keep their assertions.
- [ ] The startup coroutine, run with `write_alive`, the slash sync, the per-board sync start, `start_boot_drives`, `discovery_loop`, and `request_loop` stubbed to record their calls: the recorded order is `write_alive` first, then the slash sync, then each board's sync start in board order, then `start_boot_drives`, then the request loop, and `request_loop` receives exactly the set `start_boot_drives` returned; the discovery loop is started after the boot drives. A slash sync that raises still lets every later step run in the same order. A test fails if `write_alive` moves after any later step, if the boot drives run after the request loop starts, if `request_loop` gets an empty set or the boards, or if a slash sync failure stops the startup. (respec 1)
- [ ] `run.filed` and `run.drive_on_answer` are gone: the existing answer test (an answered item starts a pass only when `driveOnAnswer: true`), the boot test, and a discovery-projects test keep their assertions, now reaching `intake.drive_on_answer`.
- [ ] `docs/guide.md` and `README.md`: no sentence says a bot-side filing starts the drive itself or that the commands are only `/bug`, `/chore`, `/docs`; the slash paragraph and the overview `SLASH` node name `/drive` and `/status`; the guide says `/drive` is refused while an interactive manager holds the project. ENG-103's paragraphs are untouched.
- [ ] `python3 -m unittest discover -s bot/tests` passes in an environment with discord.py (CI, or the bot venv), and `lint` (`py_compile`) passes; `commands.acceptance` passes.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-18

- Underspecified: `write_alive` first and the slash sync after it were left in `on_ready` for review to read, so no test failed if the heartbeat moved later in startup, and its place relative to the reconnect guard was unstated.
- Changed: everything past the reconnect guard is one module-level startup coroutine with a stubbed call-order criterion (heartbeat runs after the guard, once per process); the `write_alive` failure case now says every request in that sweep still starts; `run_control` awaits a killed child; the real-`control.py` case needs a `TASK-GRAPH.md`; the shared state dir is listed as an unverified assumption.
- No branch work exists yet (status `needs_spec`, no branch).
