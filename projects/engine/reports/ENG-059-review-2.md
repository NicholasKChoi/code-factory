# ENG-059 review 2

Branch eng-059-bot-start-drive-at-boot, tip 6077767, merge base ba7f9db (diff `origin/main...HEAD`).
This is a full review against the re-specced ticket (Re-spec 4: Chore, with the owner-visible boot
start approved under Q62 A). The code has not changed since review 1.

## Verdict: APPROVE

There are no blocking findings. Review 1's only issue was the Type versus owner-visible behavior gap.
The Context section now records the owner's approval, so that gap is closed.

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

1. Opted-in projects start once each, opted-out projects never, and two that share a state dir both
   start: **pass**. The test is `test_each_opted_in_project_starts_once_and_opted_out_never`. Projects
   a and b share `state/`, `off` is opted out, and the boards are `[a, off, b, a]`. I ran three
   mutations and the test caught each: dedupe keyed on the state dir, the opt-in check replaced by
   `True`, and the dedupe removed.
2. A project listed on more than one board starts once: **pass**. The same test covers it, and
   removing the dedupe was caught in 5 of 5 runs (see notes).
3. The helper never raises: **pass**. `test_a_failing_project_does_not_stop_the_next` patches
   `run.start_drive` to raise on the first call. I narrowed the `except` to `KeyError` and the test
   failed.
4. `on_ready` calls the helper once, after the `if router.syncs: return` guard: **pass**, checked by
   reading the code. The call is at bot/run.py:222. It comes after the board loop that fills
   `router.syncs` (bot/run.py:214-221) and before the `discovery_loop` task. A reconnect returns at
   bot/run.py:208.
5. The stub receives `--from-answer <project>`: **pass**. I removed the flag and the test failed.
6. The `why` contains `boot` and differs from the answer, filing and discovery reasons: **pass**.
   The reason is `"bot boot"`; the others are `answer <qid>`, `/<kind> filed` and
   `discovery due (...)`. `test_the_reason_logged_says_boot` reads the drive-loop.log line. Changing
   the reason to `restart` made it fail.
7. The docs state the boot start: **pass**. All five locations are updated: the guide's discovery
   paragraph (guide.md:211), its `driveOnAnswer` paragraph (guide.md:330-331), the CRON node
   (guide.md:81), manage.md Fresh-session loop (manage.md:873), and the run.py docstring (run.py:13).
8. Chore: pre-existing tests keep their assertions: **pass**. The test-file diff only adds
   `from unittest import mock` and the new `BootDriveTest` class. The owner approved the behavior
   change (Q62 A), so it is not flagged.
9. No INVARIANTS.md regressions: **pass** (see below).

Tests:
- `commands.unit`: 74 run, OK, 21 skipped. discord.py is not installed, so BootDriveTest and
  DriveHookTest skip in that run.
- I also ran BootDriveTest and DriveHookTest with stub `discord`, `discord_transport`, `slash` and
  `intake` modules: 5 of 5 passed.
- Every mutation above was run, and I restored bot/run.py afterwards.

## Doc claims checked against the code

- guide.md: "The bot also starts a drive at boot (see `driveOnAnswer` below)". True; the start is
  limited to opted-in projects, which the referenced paragraph states.
- guide.md: "Each answer, and each bot start, then starts `scripts/drive-loop.sh` (a boot start waits
  the same one-minute debounce ...)". True. `--from-answer` sleeps `${CODE_FACTORY_DRIVE_DEBOUNCE:-60}`
  (scripts/drive-loop.sh:77-78).
- guide.md CRON node: "bot: at boot, and hourly when a discovery scanner is due". True.
- manage.md: "and for each such project when the bot starts". True. The following sentence, "waits a
  minute", also holds for a boot start.
- run.py docstring: "At startup the bot also starts a drive pass for each project with
  driveOnAnswer". True.
- The CHANGELOG entry and the commit message are true. Neither contains ticket ids or factory
  pointers.

## Invariants

- No owner answer is lost (bot/**): **holds**. `Sync`, `answered_in`, `watch` and the routing are
  unchanged. The new call runs after every `sync.start()` and cannot raise `Exception` into
  `on_ready`.
- Rules agree across agents (commands/**): **holds**. I grepped agents/, commands/, pipelines/,
  references/, templates/, README.md, docs/ and bot/ for driveOnAnswer and drive-loop.
  templates/PROJECT.md:15, pipelines/debug.md:7 and README.md:75 still hold, since none of them says
  an answer is the only trigger.
- Merging stays gated, Plugin paths stay portable, State upgrades are never skipped: not touched.

spec-checklist: Contracts (no Key surface renamed), Scope (drive-loop.sh, discovery_loop, Sync and the
slash commands are untouched), no invented constants, Naming (`start_boot_drives`), and the Discord
answer path all hold.

## Linter

`commands.lint` exited 0. shellcheck was present and reported nothing; py_compile covers bot/*.py.

## Review bot

REPO.md has no `reviewBot` block, so this section was skipped.

## Conventions

- `start_boot_drives` matches `discovery_loop` (bot/run.py:129-144): a try/except per item with
  `log.exception`, placed at module level. Its dedupe follows `discovery_projects`
  (bot/run.py:117-126), keyed on the project dir as the ticket requires.
- `BootDriveTest` follows `DriveHookTest` (bot/tests/test_discord.py:225-256). It uses the same
  setUp and tearDown swap of `run.DRIVE`/`run.STATE_DIR` and a stub script, plus an appending stub,
  a poll loop like `answer()`, and a `board()` builder helper.
- No LESSONS.md entry applies (its only entry has Paths scripts/** and migrations/**).

## Correctness

- At boot, `discovery_loop`'s start may race the boot start. One loop wins the flock; the other start
  either queues a `.rerun` (`--from-answer`) or exits 1 and is logged. The ticket accepts this.
- Children are still detached (`start_new_session=True`), so loops outlive a bot restart (Bot
  checklist).
- `STATE_DIR` exists before `start_drive` opens drive-loop.log, because `state_path()` creates it in
  the board loop first.
- I found no leaked resources and no swallowed write-path errors: the `except` only logs a failed
  spawn, which is the ticket's design.

## Non-blocking notes

- The duplicate-board check in test 1 relies on a 0.3 s wait for a third detached start. That start
  is spawned before the wait begins, so the window is only process skew. The mutation was caught in
  5 of 5 runs. A recording fake for `run.start_drive`, as test 2 uses, would make the count fully
  deterministic.
- manage.md:873 and guide.md:211 and 330-331 now run past the paragraph's ~100-column wrap. This is
  carried over from review 1.
- Every bot restart, including question-bot.sh's automatic one after a plugin update, costs a pass per
  opted-in project. The owner approved this.

## Coverage

Reviewed bot/run.py, bot/tests/test_discord.py, docs/guide.md, commands/manage.md and CHANGELOG.md.
I also read scripts/drive-loop.sh for the debounce and lock claims. I applied the REPO.md Review
checklist sections Every diff, Engine prompts and Bot; there is no REPO.md field, template or
migration change.

Not run:
- The acceptance suite, which belongs to acceptance-test.
- The new tests against a real discord.py, which is not installed (they ran with stub modules).

UI inspection does not apply: there is no browser UI and `commands.preview` is empty.
