# ENG-059: Start a drive pass for each opted-in project when the bot starts

- **Type**: Chore
- **Component**: bot
- **Milestone**: none
- **Priority**: standard
- **Risk**: standard
- **Invariants**: No owner answer is lost (Paths: bot/**; the change starts drive loops that route answers but must not alter the Sync path); Rules agree across agents (Paths: commands/**; the `commands/manage.md` Fresh-session loop text states when the bot starts the loop)
- **Unverified assumptions**: `drive-loop.sh --from-answer` exits 0 and queues one more pass (a `.rerun` file) when a loop already runs for the project, and exits 0 without starting when a manager holds the project lock (read in scripts/drive-loop.sh at origin/main); the bot tests fake the subprocess and cannot exercise that
- **LOC estimate**: 30 (bot/run.py: a module-level boot-start helper and its call in `on_ready`; docs/guide.md, commands/manage.md and CHANGELOG.md prose)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #99; discovery report reports/discovery/standalone-2026-11-16-1.md

## Context

After a bot restart, waiting work (ready tickets, open PRs, answers recorded but not yet routed) sits untouched until the next trigger. `bot/run.py` `discovery_loop` calls `discovery.sh due` once at startup and starts a loop (`start_drive`) only when a scanner is due; `answered_in` and `filed` start one only on a new answer or slash filing. Nothing starts a pass at boot, and a pass queued before the restart is lost.

`on_ready` is a closure inside `main()` that needs a live `discord.Client`, and no test in `bot/tests` touches it, so the boot start lives in a module-level helper that tests can call directly.

Owner approval (Q62 A, 2026-11-16): this stays a standalone Chore although it changes owner-visible behavior. The owner explicitly approves that every bot start launches one headless drive pass per opted-in project, which costs money, writes a `bot boot` line to `drive-loop.log`, and recurs after automatic plugin-update restarts. The Chore exception is approved; a reviewer should not flag the behavior change.

Accepted cost: a boot start with `--from-answer` waits the loop's debounce before its first pass, and it fires one pass per opted-in project even when nothing is waiting (the loop stops after one no-change pass), so each restart costs one headless pass per opted-in project. When a discovery scanner is also due at boot, `discovery_loop` calls `start_drive` without `--from-answer`; the boot loop already holds the lock, so that call exits 1 ("loop already running"), which is harmless because the pass's `next` runs the scanners.

## Scope

- `bot/run.py`: add a module-level async helper beside `discovery_loop` that takes `boards`. It de-duplicates by project dir (`os.path.dirname(board)`), not by state dir, so two projects sharing a state dir each get a start, and it skips projects without `driveOnAnswer` (`drive_on_answer`); do not reuse `discovery_projects`, which keeps one project per state dir. For each remaining project it calls `start_drive(project, <reason containing "boot">, "--from-answer")`, wrapping each project in its own try/except that logs (`log.exception`, as `discovery_loop` does), so no exception escapes the helper and one failing project does not stop the others.
- `on_ready` calls the helper exactly once, after the boards are watched, inside the existing flow past the `if router.syncs: return` guard (so a Discord reconnect does not start another round). Because the helper cannot raise, the `discovery_loop` task still starts after it.
- The start uses `--from-answer`: `drive-loop.sh` queues a pass or exits 0 when a loop already runs or a manager holds the project, and debounces. That running-loop behavior is an Unverified assumption, not something a test observes.
- Docs made untrue, by location: `docs/guide.md` discovery paragraph (the "question bot checks hourly and starts a drive..." sentence, which no longer is the only bot-started drive), the `driveOnAnswer` paragraph ("Each answer then starts `scripts/drive-loop.sh`"), and the `CRON` node of the flow diagram; each must also say a start happens at boot, and the guide text mentions the debounce delay before that first pass. `commands/manage.md` "Fresh-session loop" (the sentence that the question bot starts the loop when the owner answers) must also say the bot starts a pass for each opted-in project at boot. The `bot/run.py` module docstring gets a sentence that the bot also starts a pass for each opted-in project at boot. Add a `CHANGELOG.md` `## Unreleased` entry.
- Tests, in `bot/tests/test_discord.py`, using the `DriveHookTest` stub-script pattern (a stub drive script that records its arguments and the log the reason is written to). The existing stub overwrites its output file, so a multi-project test needs a stub that appends and a wait until N lines appear (starts are detached), as `answer()` waits for one. A search found no existing test that depends on `on_ready` starting nothing; the implementer lists any it edits. Any other test keeps its assertions.

**Out of scope:** changes to `scripts/drive-loop.sh`, the hourly `discovery_loop` check, `Sync`, slash commands, and any retry of a pass that failed before the restart.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Calling the helper with boards of opted-in and opted-out projects starts each opted-in project once and an opted-out project never, including two opted-in projects that share a state dir (both start). A test fails if the start is per state dir or per repo, or if an opted-out project is started. (respec 1)
- [ ] A project listed by more than one board is started once. (respec 1)
- [ ] The helper never raises: a test patches `run.start_drive` to raise for the first project and asserts the second project is still started and the call returns normally. (respec 1)
- [ ] The helper is called from `on_ready` once, after the `if router.syncs: return` guard, so a reconnect starts no second round; verified in review by reading `on_ready`, since no test drives `on_ready`. (respec 1)
- [ ] The boot start passes `--from-answer` and the project: the stub receives `--from-answer <project>`. (respec 1)
- [ ] The `why` passed to `start_drive`, which is written to `drive-loop.log`, contains `boot` and differs from the answer, filing, and discovery-due reasons; a test reads the stub's log line. (respec 1)
- [ ] `docs/guide.md` (discovery paragraph, `driveOnAnswer` paragraph, `CRON` diagram node), `commands/manage.md` "Fresh-session loop", and the `bot/run.py` docstring state that a start also happens at boot. (respec 2)
- [ ] Chore: pre-existing tests keep their assertions (no change to answer routing, slash filing, or the hourly discovery check). (respec 4)
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-16

- Underspecified: no testable seam for the closure-bound `on_ready`, test mechanics (patching `run.start_drive`), unobservable criteria (running loop, "says boot"), and the docs locations.
- Changed: Scope requires a module-level helper called once past the reconnect guard; criteria rewritten to observable properties; docs paragraphs named; accepted cost recorded.
- Stands: risk, out-of-scope list, and the Unverified assumption.

## Re-spec 2 - 2026-11-16

- Underspecified: `commands/manage.md` Fresh-session loop also states when the bot starts the loop, and the Rules agree across agents invariant was not listed; test-stub and due-scanner notes were missing.
- Changed: Scope, docs criterion, Invariants, and LOC now include manage.md; implementer notes on the appending stub and the harmless due-scanner start added.
- Stands: the helper design, the other criteria, and the Unverified assumption.

## Re-spec 3 - 2026-11-16

- Underspecified: Type was Chore, but every bot start now launches one paid headless drive pass per opted-in project and writes a `bot boot` line to `drive-loop.log`, which the owner sees.
- Changed: Type is Feature; the pre-existing-tests criterion no longer cites Chore. Scope and the other criteria are unchanged.
- Stands: the implementation on branch eng-059-bot-start-drive-at-boot (tip 6077767).

## Re-spec 4 - 2026-11-16

- Underspecified: Re-spec 3 moved Type to Feature, but the owner answered Q62 (A) to keep a standalone Chore and approved the owner-visible behavior change.
- Changed: Type is Chore again; the pre-existing-tests criterion is a Chore criterion again; Context records the owner approval.
- Stands: Scope, the other criteria, and the implementation on branch eng-059-bot-start-drive-at-boot (tip 6077767).
