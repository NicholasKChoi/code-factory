# ENG-059 review 1

Branch eng-059-bot-start-drive-at-boot, tip 6077767, base origin/main ba7f9db. Full review (not delta).

## Verdict: NEEDS_SPEC

No code, test, doc, lint, or convention findings. The only issue is the ticket's Type. The code is
ready to approve once the ticket is retyped or the owner keeps it as a Chore.

## Blocking findings

None in the code.

## Spec gaps (NEEDS_SPEC)

- ticket Type `Chore` contradicts its own Scope. The review rule for a Chore is "no behavior the owner
  sees changes" (acceptance-test does not run on a Chore, so review stands in for it). This ticket's
  whole purpose is behavior the owner sees: every bot start now launches a headless drive pass for each
  opted-in project, at a cost the ticket calls out ("each restart costs one headless pass per opted-in
  project"). That adds a new `bot boot` line to drive-loop.log and a CHANGELOG entry about the new
  behavior. The change cannot be made without this, so by rule it is not a Chore.
  - Decide: the manager or ticket agent retypes it (Feature, so acceptance-test runs), or the owner
    accepts it as a Chore. Re-spec 1 and 2 both kept "Chore type", but neither addressed the
    owner-visible behavior rule.
  - Cost either way is small. The diff's unit tests already cover criteria 1-3, 5 and 6, and fail
    under mutation (below). On a retype, acceptance-test probably has little to add. Then re-run
    review in delta mode with no code change, which would approve.

## Acceptance criteria

1. Opted-in projects each start once, opted-out never, two sharing a state dir both start: **pass**.
   `test_each_opted_in_project_starts_once_and_opted_out_never` (a, b share `state/`, `off` opted out,
   `a` listed twice). Mutation run by me: dedupe keyed on the state dir made this test and the
   failing-project test fail. The implementer's opt-in mutation (`True`) also failed it.
2. A project listed by more than one board starts once: **pass**. Same test; boards `[a, off, b, a]`
   expect exactly two lines.
3. Never raises; second project still starts after the first raises: **pass**.
   `test_a_failing_project_does_not_stop_the_next` patches `run.start_drive`. A try/except around the
   whole loop gives `calls == [a]`. A missing try/except errors the test.
4. Called once from `on_ready`, after the `if router.syncs: return` guard: **pass** (read).
   bot/run.py:222 `await start_boot_drives(boards)` comes after the board loop, which fills
   `router.syncs`. It comes before the `discovery_loop` task. A reconnect returns at the guard.
   `start_boot_drives` catches `Exception` per project, so `discovery_loop` still starts.
5. Passes `--from-answer <project>`: **pass**. The stub lines equal `--from-answer <project dir>`.
6. `why` contains `boot` and differs from the other reasons: **pass**. `"bot boot"` vs `answer <qid>`,
   `/<kind> filed`, `discovery due (...)`. `test_the_reason_logged_says_boot` reads the drive-loop.log
   line.
7. Docs state the boot start (guide discovery paragraph, `driveOnAnswer` paragraph, CRON node, manage.md
   Fresh-session loop, run.py docstring): **pass**. Every location is updated; each claim is checked
   below.
8. Pre-existing tests keep their assertions: **pass**. The test-file diff only adds `from unittest
   import mock` and the new `BootDriveTest` class.
9. No INVARIANTS.md regressions: **pass** (below).

Tests run: `python3 -m unittest discover -s bot/tests`: 74 run, OK, 21 skipped (discord.py is not
installed, so BootDriveTest skips there). I ran BootDriveTest separately with stubbed `discord`,
`discord_transport`, `slash`, `intake` modules: 3/3 pass. With the state-dir dedupe mutation, 2
failures. I reverted the mutation and removed the runner.

## Doc claims checked

- guide.md "a boot start waits the same one-minute debounce before its first pass": **true**.
  scripts/drive-loop.sh `--from-answer` runs `sleep "${CODE_FACTORY_DRIVE_DEBOUNCE:-60}"` after taking
  both locks. That is the same flag and the same sleep an answer start gets. The default is 60 s, which
  matches manage.md's "waits a minute". When a loop already runs (or a manager holds the project), a
  `--from-answer` start queues a `.rerun` pass or exits 0 instead. That is the same for answers, and
  the guide does not claim otherwise.
- guide.md "The bot also starts a drive at boot": true for opted-in projects; the sentence sits in the
  `driveOnAnswer` context and points to that paragraph.
- guide.md CRON node "bot: at boot, and hourly when a discovery scanner is due": true.
- manage.md "and for each such project when the bot starts": true.
- run.py docstring "At startup the bot also starts a drive pass for each project with driveOnAnswer":
  true. It requests a loop; the loop debounces and may queue instead, which is consistent with how the
  other hooks are described.
- CHANGELOG "after the usual debounce", "one headless pass per opted-in project": true (fresh start).
  When a loop is already running, the queued pass is still one pass.
- Commit message: no ticket ids or factory pointers.

## Invariants

- No owner answer is lost (bot/**): **holds**. `Sync`, `answered_in`, `watch`, and the routing are
  unchanged. The new call runs after every `sync.start()`, and it cannot raise `Exception` into
  `on_ready`.
- Rules agree across agents (commands/**): **holds**. I grepped agents/, commands/, pipelines/,
  references/, README.md, templates/ and docs/ for driveOnAnswer and drive-loop. pipelines/debug.md:7
  and templates/PROJECT.md:15 ("an owner answer starts scripts/drive-loop.sh") still hold. Neither
  says "only".
- Merging stays gated, Plugin paths stay portable, State upgrades: not touched. No new gh calls, no
  plugin paths, no REPO.md or state format change.

spec-checklist: Contracts (no Key surfaces renamed), Scope (drive-loop.sh, discovery_loop, Sync and
slash all untouched), Naming (`start_boot_drives` states its intent), Discord answer path: all hold.

## Linter

`commands.lint` exit 0 (shellcheck present, clean). py_compile also covers bot/tests/*.py.

## Review bot

REPO.md has no `reviewBot` block; skipped.

## Conventions

- `start_boot_drives` matches `discovery_loop` (bot/run.py:131-144): per-item try/except with
  `log.exception`, and the module-level placement is the same. Dedupe keyed on the project dir follows
  the `discovery_projects` shape (bot/run.py:120-128), with a different key as the ticket asks.
- `BootDriveTest` follows `DriveHookTest` (bot/tests/test_discord.py:225-256): same setUp/tearDown that
  swaps `run.DRIVE`/`run.STATE_DIR`, a stub script, and a poll loop like `answer()`. It has an
  appending stub as the ticket directs, and a `board()` builder helper for shared setup.

## Correctness

- Race with `discovery_loop` at boot: both may spawn drive-loop.sh. Whichever takes the flock first
  runs. A later `--from-answer` start queues `.rerun` and exits 0; a later no-flag start exits 1 and is
  only logged. One loop runs in either case, which matches the ticket's accepted cost.
- Children are detached (`start_new_session=True`) in `start_drive`, unchanged, so loops outlive a bot
  restart (Bot checklist).
- No leaked resources: `start_drive` closes its log handle, and the subprocess is detached by design.

## Non-blocking notes

- commands/manage.md:873 and docs/guide.md:211, 330-331 now run past the ~100-column wrap of their
  paragraphs. Some nearby lines already do, so this is only a style note.
- In `test_each_opted_in_project_starts_once_and_opted_out_never`, the return value of
  `self.started(2)` is ignored and the file is read again after a 0.3 s sleep. That is correct (the
  re-read catches a late third start), just slightly redundant.
- Each bot restart, including the automatic one question-bot.sh does after a plugin update or a board
  set change (scripts/question-bot.sh:82), now costs a pass per opted-in project. The ticket accepts
  this. Noting it for the owner.

## Coverage

Reviewed: bot/run.py, bot/tests/test_discord.py, docs/guide.md, commands/manage.md, CHANGELOG.md, and
scripts/drive-loop.sh (read for the debounce claim). Not run: acceptance suite (not review's).
BootDriveTest ran only with stubbed modules, since discord.py is not installed. UI inspection: not
applicable (no browser UI; `commands.preview` empty). The REPO.md Review checklist sections for Every
diff, Engine prompts and Bot were all applied.
