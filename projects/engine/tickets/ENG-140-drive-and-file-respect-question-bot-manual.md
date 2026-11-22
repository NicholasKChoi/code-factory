# ENG-140: drive and file honor questionBot: manual when they start the bot

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents (`commands/drive.md` and `commands/file.md` must say the same as `commands/manage.md` Bot and `docs/guide.md`); Plugin paths stay portable (the edited commands keep `${CLAUDE_PLUGIN_ROOT}`); State upgrades are never skipped (only a comment in `templates/PROJECT.md` changes, no field, so no migration); Merging stays gated (the search names `agents/`, `pipelines/`; no `gh pr` call is added)
- **Unverified assumptions**: none
- **LOC estimate**: 20 (prose in `commands/drive.md`, `commands/file.md`, `docs/guide.md`, `templates/PROJECT.md` comment, `CHANGELOG.md`; no business logic)
- **Depends on**: ENG-128
- **On merge**: none
- **Source**: follow-up to ENG-128, `reports/ENG-128-review-8.md` non-blocking note 4

## Context

ENG-128 adds `question-bot.sh start --respect-manual <board>`, which registers and starts nothing, prints a skip line, and exits 0 when the `PROJECT.md` beside the board sets `questionBot: manual`; only `commands/manage.md` passes it. The exit-4 handling in `commands/drive.md` (Ask for the drive) and `commands/file.md` runs `question-bot.sh start "$PROJECT_DIR/QUESTIONS.md"` without it, so on a `manual` project those commands start the bot the owner said to leave alone, and `templates/PROJECT.md` ("the manager never starts it") and `docs/guide.md` step 3 understate who starts it. The fix is prose only: the decision is already in `scripts/question-bot.sh`, which these commands call.

Docs: `docs/guide.md` Discord question bot (step 3, and the `/code-factory:file` and `/code-factory:drive` paragraph), `templates/PROJECT.md` (`questionBot` comment)

## Scope

Read at the ENG-128 branch tip (`eng-128-question-bot-start-unreachable-and-manual`), whose end state this ticket builds on.

- `commands/drive.md`, Ask for the drive, exit 4 branch: the `question-bot.sh start` call passes `--respect-manual`. The agent tells the outcomes apart by the script's exit and stdout: exit 0 with a stdout line starting `skipped:` is a skip (the prefix the ENG-128 tip prints, `skipped: <path>/PROJECT.md sets questionBot: manual, so the owner runs the bot`, in `scripts/question-bot.sh` start); any other exit 0 is a start. A skip is a success that starts nothing: the reply does not say the bot starts the drive; it says the project's `questionBot: manual` leaves starting the bot to the owner and the drive request waits for the owner's bot, and it does not show the `control.py` stdout (the normal-shell fallback), since the owner's bot serves the request. A start keeps today's reply. A non-zero exit from the script (including exit 4 with a `normal-shell:` line) keeps today's failure handling, as does the `QUESTIONS.md`-absent case.
- `commands/file.md`, the same exit 4 branch: the same change and the same skip test, with "the item is filed" kept in the skip reply.
- `docs/guide.md`: the `/code-factory:file` and `/code-factory:drive` paragraph says the command starts the bot "once if the project has a `QUESTIONS.md`"; it becomes untrue on a `manual` project. Step 3 is checked for consistency.
- `templates/PROJECT.md` `questionBot` comment: "the manager never starts it" no longer covers only the manager; reword to cover every command that starts the bot.
- `CHANGELOG.md` `## Unreleased` entry.
- Search `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, and the `templates/PROJECT.md` comment (the paths criterion 3 covers) for other statements of who starts the bot or other `question-bot.sh start` calls (the ENG-128 review found only `manage.md`, `drive.md`, `file.md`; `commands/init.md` and `commands/upgrade.md` name it only for permission rules, and the `manage.md` Bot command without the option is the one the owner runs from a normal shell); each statement or agent-run call that starts the bot without the option is fixed or reported.

**Out of scope:** `scripts/question-bot.sh` and its tests, `commands/manage.md`, a migration (no field changes), the unreworded `scripts/question-bot.sh` messages from ENG-128 review notes 2 and 3.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 1) Prose-only fix. Scenario: `/code-factory:drive` on a project whose `PROJECT.md` sets `questionBot: manual`, with a `QUESTIONS.md`, where `control.py` exits 4. Base `commands/drive.md` tells the agent to run `question-bot.sh start` with no option, so the bot starts and the reply says the bot starts the drive. The corrected prose has the agent run it with `--respect-manual`, read exit 0 with a stdout line starting `skipped:` as a skip, start nothing, not show the `control.py` stdout, and tell the owner the bot is theirs to run and the request waits for it. The same scenario for `/code-factory:file` with a filed item. The implementer's report quotes the base prose (file and base SHA) and the changed prose for both files; a missing or non-discriminating record is a `test` finding.
- [ ] (respec 1) On an `auto` project (script exit 0 with no stdout line starting `skipped:`), and when the script exits non-zero, `drive.md` and `file.md` still show the same replies as before.
- [ ] (respec 1) No statement in `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, or the `templates/PROJECT.md` comment says that every mode, `drive`, or `file` starts the bot regardless of `questionBot` (doc wording only, scoped to those paths).
- [ ] `CHANGELOG.md` `## Unreleased` has an entry.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-22

- Underspecified: how the agent tells a skip from a start (both exit 0), whether a skip shows the `control.py` stdout, and Scope's search dirs differed from criterion 3's.
- Changed: Scope states exit 0 with a stdout line starting `skipped:` is a skip and any other exit 0 a start, and a skip reply omits the `control.py` stdout; criteria 1-3 tagged; criterion 3 and the Scope search cover the same paths.
- No branch work exists yet; nothing to carry over.

## Rework 1 - 2026-11-22 (review, text)

Findings (reports/ENG-140-review-6.md; reviewed tip cc858c7), both (text):
- commands/file.md:48-49: the skipped-start reply never says `questionBot: manual` leaves starting the bot to the owner.
- docs/guide.md:402-405: "and otherwise shows how to run the drive from a normal shell" reads as covering a manual project.

Required fixes:
- [x] Apply the commands/file.md:48-49 replacement text from review-4's report (review-6) verbatim.
- [x] Apply the docs/guide.md:402-405 replacement text from review-6 verbatim.
