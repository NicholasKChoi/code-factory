# ENG-136 review 4

Branch eng-136-remove-bot-discovery-loop, tip 4544bf912ed35c7beae5e411eff179f33f1924c3, base origin/main 3af2768. Full review (first review of this ticket).

**Verdict: REQUEST CHANGES**

## Blocking findings

1. `bot/tests/test_discord.py:546-548` - test - The startup-order test's two changed assertions (the `calls` list without `"discovery"`, and `len(tasks) == 1`) have no failing break in any implementer report: ENG-136-implementer-3.md's Mutation checks say "NOT run" because discord.py is not installed, so the whole `StartupTest` was skipped and never ran. Why it matters: nobody has seen this test run, let alone fail. Direction: run the test where discord.py is installed, and record a failing break for each changed assertion in the implementer report:
   - `len(tasks)`: at `bot/run.py:200`, add a second `tasks.append(asyncio.create_task(asyncio.sleep(0)))` before the request-loop append. tasks goes from 1 to 2, so `assertEqual(len(tasks), 1)` fails.
   - `calls`: at `bot/run.py:197-199`, move `booted = await start_boot_drives(boards)` above the board-sync loop. calls goes from `[..., ("board", b1), "boot", ...]` to `[..., "boot", ("board", b0), ...]`, so the list assertion fails.
   If discord.py cannot be provided (REPO.md Tooling gaps: there is no pip or venv in the sandbox), report `blocked` with that reason instead of `needs_review`.

2. `bot/tests/test_discord.py:545,548` - test - Criterion 1 says "A test fails if a discovery task is still appended". As written, the test cannot fail that way on an assertion. The realistic wrong implementation is the base's `tasks.append(asyncio.create_task(discovery_loop(boards)))`, an infinite `while True` with `asyncio.sleep(3600)` that this test no longer patches. With it, `await asyncio.gather(*tasks)` at line 545 never returns, so the run hangs and never reaches `assertEqual(len(tasks), 1)`. A timeout is not a failure on the test's own check. Direction: assert `self.assertEqual(len(tasks), 1)` right after `run.start_up(...)` returns and before `await asyncio.gather(*tasks)`. IsolatedAsyncioTestCase cancels any task still pending at teardown. The break to record: restore the base line `tasks.append(asyncio.create_task(discovery_loop(boards)))` with the base `discovery_loop` (or any never-finishing coroutine) at `bot/run.py:200`, before the request-loop append. Precondition: start_up appends only the request-loop task. tasks goes from 1 to 2, and the test fails at the len assertion with no hang.

3. `docs/guide.md:269-270` - contract (text) - "with `driveOnAnswer: true`, the question bot's boot drive is one such loop start, so discovery keeps running with no terminal open" says more than the code does. A drive loop ends when a pass changes nothing (`scripts/drive-loop.sh:2-3`), and no bot task re-checks the schedule any more. After boot, a due scanner runs only when the bot next starts a loop (an answer, a drive request, or a bot restart). It does not "keep running" on its interval. Before this diff, the hourly check is what made that clause true. Direction: replace that clause, from "with `driveOnAnswer: true`," through "(see `driveOnAnswer` below).", with:
   "with `driveOnAnswer: true`, every drive the question bot starts (at its boot, on an answer, or for a drive request) is one such loop start, so discovery runs with no terminal open whenever the bot starts a loop (see `driveOnAnswer` below)."
   Facts kept: the `driveOnAnswer: true` condition, the bot's boot drive as a loop start, no terminal needed, the pointer to `driveOnAnswer` below. Fact dropped as the defect: that discovery "keeps running".

4. `bot/run.py:14-16` - convention (text) - Rewrapping the module docstring left line 15 at 163 characters. Every other line in the file is at most 105 (the nearby docstring lines wrap near 100, `bot/run.py:6-14`). Direction: replace lines 14-16 with exactly these four lines:
   ```
   (bot/slash.py). The bot starts drive loops: at startup for each project with driveOnAnswer, on an
   answer for such a project, and for each drive request control.py leaves. Every REQUEST_CHECK
   seconds it rewrites its bot.alive heartbeat, which control.py reads to tell whether a bot serves a
   project, and takes the served projects' drive requests.
   ```
   Facts kept: the three starts, the REQUEST_CHECK heartbeat rewrite, what control.py reads it for, and the request sweep.

## Spec gaps

None.

## Acceptance criteria

- Startup starts no discovery task, and a test asserts the order and that the only task is the request loop: **fail**. The code is correct: `bot/run.py:196-200` appends only `request_loop` after the boot drives. The test, however, cannot fail on its assertion when a discovery task is re-appended (finding 2), and it has never run (finding 1).
- Removed functions and constants are deleted, not stubbed: **pass** for the code. `discovery_loop`, `discovery_projects`, `DISCOVERY`, and `DISCOVERY_CHECK` are gone, and a grep of `bot/`, `docs/`, `commands/`, `agents/`, `references/`, `pipelines/`, and `scripts/question-bot.sh` finds no reference. No test asserts their absence. The "fails `commands.unit` with an import or attribute error" half is **unverified**: the Discord tests skip locally (no discord.py).
- Every other test in `bot/tests/` keeps its assertions, and the edited tests are listed: **pass**. Only `StartupTest` was edited and `DiscoveryProjectsTest` removed, both as the ticket allows, and the implementer lists both.
- No doc states the bot's hourly check, and the diagram's bot node names only starts the bot still makes: **pass**. The `CRON` node is "bot: at boot", and neither doc names an hourly check any more. Finding 3 is a separate overstatement.
- discovery.md and guide.md agree that the drive-loop start is the schedule: **pass**. `pipelines/discovery.md:15-16` says "the next drive-loop start picks up a new issue", which agrees with `commands/manage.md:1191-1195`.
- CHANGELOG Unreleased entry: **pass**. The entry is accurate against the whole branch diff.
- No INVARIANTS.md regressions: **pass** (see below).

## Invariants touched

- No owner answer is lost (bot/**): holds. The answer hook (`intake.drive_on_answer` use at `bot/run.py:97,113`), `start_up`'s order, and the sync paths are unchanged, and `intake` is still imported and used.
- Rules agree across agents: holds. No file in agents/, commands/, pipelines/, or references/ still names an hourly bot check, and manage.md, discovery.md, and the guide agree on loop-start discovery.
- Merging stays gated: holds. Doc sentence only, no gh calls.
- Plugin paths stay portable: holds. discovery.md adds no paths.

spec-checklist: all applicable items hold. No Key-surface names changed, nothing out of scope is implemented, no invented constants, and no REPO.md, state, or template change, so no migration is needed.

## Lint

`commands.lint` passes (bash -n, py_compile, shellcheck all clean). pyflakes is not installed. I checked unused imports by reading: `shutil` and `tempfile` in the test file are still used elsewhere, and nothing in `bot/run.py` became unused.

## Bot reconciliation

REPO.md has no `reviewBot` block, so I skipped this section.

## UI inspection

Not run: `commands.preview` is empty and the diff changes no browser UI.

## Non-blocking notes

- `docs/guide.md:269` is a long, unwrapped line. It was long at the base too, so I am not flagging it.
- Unit run in the scratch: 113 tests ran, OK, 36 skipped (every Discord test, the edited one included).

## Coverage

Reviewed `bot/run.py`, `bot/tests/test_discord.py`, `docs/guide.md`, `pipelines/discovery.md`, and `CHANGELOG.md`, the whole diff. Siblings and context read: the `scripts/drive-loop.sh` header, `commands/manage.md` loop-start discovery, and `design/M3.md` (M3.3 rows). REVIEW.md does not exist. REPO.md Review checklist: I applied Every diff and Bot. No Scripts, Hook, or Engine-prompt code changed; `pipelines/discovery.md` is a single sentence, which I traced. I could not run the Discord tests (no discord.py, no pip).
