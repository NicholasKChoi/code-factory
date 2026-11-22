# ENG-136: Remove the bot's hourly discovery loop

- **Type**: Feature
- **Component**: bot
- **Milestone**: M3
- **Priority**: medium
- **Risk**: standard
- **Invariants**: No owner answer is lost (`bot/**` matches `bot/run.py`; `start_up` and the answer hook that carries answers to drives are untouched, only the discovery task goes); Rules agree across agents (`pipelines/discovery.md` must agree with `commands/manage.md` and the guide on who schedules discovery); Merging stays gated (`pipelines/discovery.md` matches `pipelines/**`; the change is a doc sentence and opens, un-drafts, and merges nothing); Plugin paths stay portable (`pipelines/discovery.md` names plugin files only as `${CLAUDE_PLUGIN_ROOT}/...`)
- **Unverified assumptions**: none
- **LOC estimate**: 45 (`bot/run.py`: delete `discovery_projects`, `discovery_loop`, the `DISCOVERY` and `DISCOVERY_CHECK` constants, one `start_up` line, two docstring clauses; removed lines, no added logic; tests, docs, and CHANGELOG excluded)
- **Depends on**: ENG-135
- **On merge**: none
- **Source**: MILESTONES.md M3.3; design/M3.md Behavior rules "discovery schedule" row; plan M3 outline D; GitHub issue #132

## Context

Once a drive loop runs due scanners at its own start (ENG-135), the bot's hourly `discovery_loop` is a second scheduler that starts a loop only to have the loop's start check discovery. M3.3 makes the loop start the single scheduler, so the bot's hourly check goes away and the bot keeps starting loops only at boot, on an answer, and for a drive request.

## Scope

Code read at `origin/main` `9920532`; `docs/guide.md` and `pipelines/discovery.md` as ENG-135 leaves them (its Scope leaves the `CRON` node, the hourly sentence, and the watermark sentence to this ticket).

1. **`bot/run.py`**: remove `discovery_loop`, `discovery_projects`, and the constants `DISCOVERY` and `DISCOVERY_CHECK`; `start_up` appends only the request-loop task (signature unchanged, the order of the other startup steps unchanged); the module docstring's list of when the bot starts a drive and `start_up`'s docstring drop the "when a discovery scanner is due" start and the "discovery and request loops" wording. Remove imports and helpers only the removed code used (check `intake.drive_on_answer` is still used by the answer hook before touching `bot/intake.py`; it is not part of this change). The bot's other starts (boot drives, on answer, drive requests) are unchanged, and all of them still pass `drive-loop.sh` the flags they pass today.
2. **`bot/tests/test_discord.py`**: remove `DiscoveryProjectsTest`; the startup-order test that patches `discovery_loop` drops that patch and its `"discovery"` call entry and expects one task, not two. Search found no other test of the removed code; every other test keeps its assertions.
3. **`docs/guide.md`**: the flow diagram's `CRON` node ("bot: at boot, and hourly when a discovery scanner is due") becomes untrue; the discovery paragraph's sentence that with `driveOnAnswer: true` the question bot checks hourly and starts a drive when one is due becomes untrue (discovery runs at each drive-loop start; the bot's boot drive is one such start). Keep the paragraph's statements of what ENG-135 states.
4. **`pipelines/discovery.md`**: the watermark sentence "so the bot's hourly check picks up a new issue within the hour" becomes untrue; a newly numbered issue is picked up at the next drive-loop start.
5. **`CHANGELOG.md`** `## Unreleased`: one entry.

Other docs checked: a search of `bot/`, `docs/`, `README.md`, `commands/`, `agents/`, `references/`, and `scripts/question-bot.sh` for the removed names and for hourly or due-scanner starts found only the places above.

Overlap with tickets in flight (rebase onto whichever merges first):
- ENG-135 (dependency, `draft`): `docs/guide.md` discovery paragraph and flow diagram, `pipelines/discovery.md`; this ticket edits only the sentences ENG-135 leaves.
- ENG-131, ENG-132, ENG-133, ENG-134 (`draft`): `docs/guide.md` and `CHANGELOG.md` at other sections.
- ENG-123, ENG-128 (`in_progress`): `docs/guide.md` and `CHANGELOG.md` at other sections.
- ENG-129 (`in_progress`), ENG-130 (`needs_spec`): `CHANGELOG.md` only.

**Out of scope:** the bot's boot drives, answer-triggered drives, and request loop; `bot/intake.py`; `scripts/discovery.sh` and its `due` command; loop-start discovery itself (ENG-135); a migration (no `REPO.md` field, state file format, or state dir layout changes). The bot restarts itself on a `bot/` change.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] The bot starts no task that checks for due scanners: a test of `start_up` asserts that after startup the only task it appended is the request loop, and that the other steps keep their order (heartbeat, slash sync, board syncs, boot drives, then the request loop). A test fails if a discovery task is still appended.
- [ ] The removed functions and constants are deleted, not stubbed: a leftover reference in `bot/` or its tests fails `commands.unit` with an import or attribute error, and no test asserts their absence.
- [ ] Every other test in `bot/tests/` keeps its assertions; the implementer lists each test edited (expected: the startup-order test, and `DiscoveryProjectsTest` removed).
- [ ] No doc states that the bot checks for due scanners hourly or starts a drive for one: `docs/guide.md` and `pipelines/discovery.md` no longer name the bot's hourly check, and the guide's flow diagram's bot node names only the starts the bot still makes. Scope: those two doc paths.
- [ ] `pipelines/discovery.md` and `docs/guide.md` agree with the drive-loop start as the schedule (as stated by ENG-135 in `commands/manage.md`): a new issue is picked up at the next loop start.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the change.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-11-22 (review)

Findings (full text and replacement lines in reports/ENG-136-review-4.md; reviewed tip 4544bf9):
- bot/tests/test_discord.py:546-548: the changed startup-order assertions have no recorded failing break.
- bot/tests/test_discord.py:545,548: restoring the discovery task hangs `await asyncio.gather(*tasks)` before `len(tasks)` is asserted, so criterion 1 cannot fail.
- docs/guide.md:269-270: "so discovery keeps running with no terminal open" overstates (text).
- bot/run.py:15: docstring line is 163 chars (text).

Required fixes:
- [x] Move `assertEqual(len(tasks), 1)` before the gather in the startup-order test.
- [x] Record a failing break for each changed assertion (mutation record). If discord.py is not installed and cannot be provided, report `blocked`, not `needs_review`.
- [x] Apply the docs/guide.md:269-270 replacement text from review-4 verbatim.
- [x] Rewrap bot/run.py:15 with the replacement lines from review-4 verbatim.
