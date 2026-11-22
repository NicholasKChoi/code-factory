# ENG-140 review 6

Branch eng-140-drive-file-respect-question-bot-manual, tip cc858c771f11be618d020ff13ccbfbefdfbb5acb, base origin/main 3af2768. Full review (first review of this branch).

**Verdict: REQUEST CHANGES** (two text-only findings)

## Blocking findings

1. `commands/file.md:48-49` - contract (text) - The skip reply in `file.md` only says "the item is filed and the drive request waits for the owner's bot". Unlike `drive.md:44` ("Say so and that the drive request waits..."), it never tells the owner that `questionBot: manual` leaves starting the bot to them. Criterion 1 requires the same scenario for `file` to "tell the owner the bot is theirs to run and the request waits for it", and Scope asks for "the same change" as drive. This matters because exit 4 means no bot serves the project. If the owner is not told to start their bot, the request waits with nothing to serve it, and `file` and `drive` give different replies to the same outcome (Rules agree across agents). Direction: replace
   `Say the item is filed and the drive request waits for the owner's bot,`
   (it spans the line break before `owner's bot`) with exactly
   `Say the item is filed, that the project's \`questionBot: manual\` leaves starting the bot to the owner, and that the drive request waits for the owner's bot,`
   Facts that must survive: the item is filed; the drive request waits for the owner's bot. The text after the comma, "and do not show the `control.py` stdout (the owner's bot serves the request)", is unchanged.

2. `docs/guide.md:402-405` - contract (text) - The edited sentence reads "...starts the bot once if the project has a `QUESTIONS.md` and `PROJECT.md` does not set `questionBot: manual` (then the request waits for the bot you run), and otherwise shows how to run the drive from a normal shell." Read literally, "otherwise" covers the `manual` case, so the sentence says a `manual` project gets the normal-shell instructions. The commands now hide exactly that output on a skip (`drive.md:44-45`, `file.md:49`: "do not show the `control.py` stdout"). Direction: replace the whole sentence from `When no bot serves the project yet,` through `drive from a normal shell.` with exactly
   `When no bot serves the project yet, the command starts the bot once if the project has a \`QUESTIONS.md\`, unless \`PROJECT.md\` sets \`questionBot: manual\`: then it starts nothing and the request waits for the bot you run. Without a \`QUESTIONS.md\`, or when the start fails, it shows how to run the drive from a normal shell.`
   Facts that must survive: this applies only when no bot serves the project yet; the start happens once and needs a `QUESTIONS.md`; on `manual` the request waits for the bot you run; otherwise the command shows the normal-shell drive instructions. The new clause "or when the start fails" is true: on a non-zero exit, `drive.md:46` and `file.md:50-51` show the `control.py` stdout, which carries the fallback.

## Spec gaps

None.

## Acceptance criteria

- C1 (respec 1, prose-only Bug record): **fail** (finding 1).
  - The record is in implementer-5. I checked the quoted base prose against `git show origin/main:commands/drive.md` lines 41-42 and it matches; the base gives the wrong behavior (it starts the bot with no option).
  - Changed drive prose: passes `--respect-manual`, reads exit 0 plus a `skipped:` line as a skip, hides the `control.py` stdout, and tells the owner the bot is theirs and the request waits. The `skipped:` prefix matches `scripts/question-bot.sh:257`.
  - The `file.md` skip reply leaves out the "bot is theirs to run" part.
- C2 (respec 1, auto and non-zero replies unchanged): **pass**.
  - "On any other exit 0 say the bot starts the drive" (and "the item is filed and the bot starts the drive" in file) is the base "On success" reply.
  - The non-zero exit handling and the `QUESTIONS.md`-absent branch are word-for-word the base text.
- C3 (respec 1, no statement says every mode, drive, or file starts the bot regardless of `questionBot`): **pass**.
  - I grepped commands/, agents/, pipelines/, references/, docs/, and templates/PROJECT.md for `question-bot.sh`, `questionBot`, and "starts the bot / start the bot / starts it".
  - Guide step 3, the guide file/drive paragraph, and the template comment are qualified.
  - `guide.md:140,165` describe what the script does in general. `manage.md:564` is the owner's normal-shell command. `init.md` and `upgrade.md` mention it only for permission rules.
- C4 (CHANGELOG): **pass**. I reread the whole Unreleased entry against the branch diff and every clause holds.
- C5 (no INVARIANTS regressions): **pass**. See below.

## Invariants

- Rules agree across agents: holds for manage.md Bot (skip is success, `--respect-manual`) against drive, file, guide, and template, apart from the drive/file reply asymmetry in finding 1.
- Plugin paths stay portable: holds. Both edited calls keep `${CLAUDE_PLUGIN_ROOT}`.
- State upgrades are never skipped: holds.
  - No field changes. The `templates/PROJECT.md` comment and the comment that `migrations/010-question-bot-mode.sh` inserts both changed.
  - Migration 010 is still under Unreleased and `templates/REPO.md` stateVersion is 10, so editing its inserted text needs no new migration.
- Merging stays gated: holds. No `gh pr` call is added.

## Pre-existing tests

None edited. The implementer edited migration 010's FIELD text so it matches the template that the untouched `tests/acceptance/test_question_bot_mode_migration.py` compares against. That is a production change, not a changed assertion.

## Mutation record

Not applicable: no tests were added or changed, and the ticket is a prose-only Bug judged by its quoted-prose record.

## Lint

`commands.lint` ran through run.sh in the scratch and exited 0 with no output (bash -n, py_compile, shellcheck -S warning).

## Bot reconciliation

REPO.md has no `reviewBot` block, so this was skipped.

## UI inspection

Skipped: `commands.preview` is empty and there is no browser UI.

## Non-blocking notes

- Projects whose state already ran migration 010 (from main before this merges) keep the old comment "the manager never starts it". The comment is not a field, so this is harmless.
- `drive.md` and `file.md` both start with "Show (`control.py`) stdout as the reply". The exit-4 skip clause overrides that locally, which reads clearly enough.

## Coverage

- Reviewed `commands/drive.md`, `commands/file.md`, `docs/guide.md` (step 3, the file/drive paragraph, and the service paragraph), `templates/PROJECT.md`, `migrations/010-question-bot-mode.sh`, and `CHANGELOG.md`.
- Also read `scripts/question-bot.sh` (start, `manual_project`), `commands/manage.md` Bot (545-565), and the migration 010 test.
- REPO.md review checklist: Every diff and Engine prompts applied. Scripts applied to the migration edit, which has no destructive step. Bot and Hook do not apply.
- There is no REVIEW.md and no LSP. Commit messages are clean (no ids, no PR numbers).
