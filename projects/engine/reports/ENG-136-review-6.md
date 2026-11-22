# ENG-136 review 6

Branch eng-136-remove-bot-discovery-loop, tip 1428e6ba2d192ef2cd1fde6b22779a6907193601, base origin/main 3af2768. This is a full review after Rework 1. Review 4 bounced the task, and this gate ran in full on the whole diff `origin/main...HEAD`. The delta 4544bf9..1428e6b was also checked against review 4's Required fixes.

**Verdict: APPROVE**

## Blocking findings

None.

## Rework 1 fixes (review 4)

- Finding 1 (no failing break recorded for the changed assertions): fixed. ENG-136-implementer-5.md's Mutation checks ran with discord.py 2.4.0 in a `mutate-ENG-136` scratch. Break 1 appends a never-finishing task before the request-loop append, and `assertEqual(len(tasks), 1)` fails with `2 != 1` and no hang. Break 2 moves `start_boot_drives` above the board syncs, and the `calls` list assertion fails. That covers both changed items. `assertIs(calls[-1][1], booted)` is unchanged and outside the checked unit. Both breaks were run against the current tip's test and code, since the delta made no later change.
- Finding 2 (a hang hides the len assertion): fixed. `bot/tests/test_discord.py:543` asserts `len(tasks) == 1` before `await asyncio.gather(*tasks)`.
- Finding 3 (guide text): applied verbatim at `docs/guide.md:269`. It still keeps every fact review 4 listed: the `driveOnAnswer: true` condition, the boot drive as a loop start, no terminal needed, and the pointer to `driveOnAnswer` below.
- Finding 4 (docstring wrap): applied verbatim at `bot/run.py:14-17`. No line in `bot/run.py` is longer than 105 characters.
- The delta touches only those three files and changes nothing else.

## Spec gaps

None.

## Acceptance criteria

1. Startup starts no discovery task, and a test checks the order and that the request loop is the only task: **pass**. `bot/run.py:185-201` appends only `request_loop` after the boot drives. The StartupTest asserts the task count before the gather and asserts the full call order. Breaks 1 and 2 fail it on its own assertions.
2. The removed functions and constants are deleted, not stubbed: **pass**. A grep of bot/, docs/, commands/, agents/, references/, pipelines/, scripts/ and README.md finds no `discovery_loop`, `discovery_projects`, `DISCOVERY_CHECK`, or hourly bot check. No test asserts that they are absent. With discord.py installed, `commands.unit` runs 113 tests with OK and 0 skipped, so a leftover reference in `start_up` would raise a NameError in StartupTest.
3. Every other test in bot/tests/ keeps its assertions, and the edited tests are listed: **pass**. Only StartupTest was edited and DiscoveryProjectsTest removed, both as the ticket expects. The implementer reports list both.
4. No doc states the bot's hourly check, and the diagram's bot node names only starts the bot still makes: **pass**. `docs/guide.md:87` reads `CRON["bot: at boot"]`. `pipelines/discovery.md:15-16` and `docs/guide.md:269` no longer name an hourly check.
5. discovery.md and guide.md agree that the drive-loop start is the schedule: **pass**. Both agree with `commands/manage.md:957,1059` and with the loop-start discovery in the `scripts/drive-loop.sh` header (lines 44-57).
6. The CHANGELOG has an Unreleased entry: **pass**. I reread the entry against the whole branch diff, and it is accurate.
7. No INVARIANTS.md regressions: **pass**.

## Invariants touched

- No owner answer is lost (bot/**): holds. The answer hook (`bot/run.py:92-100`), `start_boot_drives`, `request_loop`, and the board syncs are unchanged, and `intake` is still used.
- Rules agree across agents: holds. No agent, command, pipeline, or reference names an hourly bot check, and manage.md, discovery.md, and the guide agree.
- Merging stays gated: holds. The pipelines change is one doc sentence and adds no gh calls.
- Plugin paths stay portable: holds. The diff adds no paths.

spec-checklist: every item that applies holds. No Key-surface names change, nothing out of scope is implemented, no constant is invented, and no REPO.md, template, or state format changes, so no migration is needed.

## Lint

`commands.lint` passes (rc 0: bash -n, py_compile, shellcheck). The diff adds no line over 105 characters. The long lines in test_discord.py (368, 459, 501, 718, 776, 782) were there before this diff.

## Tests run

`python3 -m unittest discover -s bot/tests` ran in my scratch with discord.py, provisioned by `uv venv` and `uv pip install -r bot/requirements.txt`: 113 ran, OK, none skipped. I ran no mutations.

## Bot reconciliation

Skipped: REPO.md has no `reviewBot` block.

## UI inspection

Not run: `commands.preview` is empty, and the diff changes no browser UI.

## Non-blocking notes

- `docs/guide.md:269` says every drive the bot starts "is one such loop start". When a `--from-answer` start finds a loop of the project already running, `drive-loop.sh` sets the rerun flag (`scripts/drive-loop.sh:101`) and does not start a new loop, so discovery does not run again for that start. The running loop already ran discovery at its own start, so the sentence is true in practice. The text is review 4's dictated replacement, so I am not raising it as a finding.
- `docs/guide.md:269` is one long unwrapped line, and it was long at the base too.

## Coverage

I reviewed the whole diff: `bot/run.py`, `bot/tests/test_discord.py`, `docs/guide.md`, `pipelines/discovery.md`, and `CHANGELOG.md`. For context I read the `scripts/drive-loop.sh` header and discovery code, the loop-start discovery rows in `commands/manage.md`, and the start paths in `bot/run.py` (`start_drive`, the answer hook, `take_request`). From the REPO.md Review checklist I applied Every diff and Bot. No Scripts, Hook, or Engine-prompt code changed beyond one sentence in pipelines/discovery.md, which I traced. REVIEW.md does not exist.
