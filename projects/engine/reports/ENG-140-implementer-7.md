# ENG-140 implementer 7 (Rework 1, text only)

- Branch: eng-140-drive-file-respect-question-bot-manual, tip ca4686259dfef056efe6d7db26c5b76b51869a76 (was cc858c7)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-140-drive-file-respect-question-bot-manual
- checkout.sh task: reused, no origin/<branch> ref, so no own-commit check; tip unchanged.

## Files touched
- commands/file.md: skip reply now reads "Say the item is filed, that the project's `questionBot: manual` leaves starting the bot to the owner, and that the drive request waits for the owner's bot, and do not show the `control.py` stdout (the owner's bot serves the request)." (review-6 finding 1, verbatim).
- docs/guide.md: file/drive paragraph sentence replaced with review-6 finding 2 text, verbatim.
- Ticket Rework 1 boxes ticked (both).

## Doc claims
- guide: "unless `PROJECT.md` sets `questionBot: manual`: then it starts nothing and the request waits for the bot you run. Without a `QUESTIONS.md`, or when the start fails, it shows how to run the drive from a normal shell." True per commands/drive.md and commands/file.md exit-4 branches (skip hides stdout; non-zero exit and absent QUESTIONS.md show it).
- file.md sentence: true per its own `skipped:` branch and scripts/question-bot.sh:257.

## Tests / mutation
No tests added or changed (prose only; no mutation checks, no regress scratch). Lint (`commands.lint` via run.sh): exit 0. Build, codegen: not set / not applicable. Unit suite not run: no code touched.

Note: file.md now states "`questionBot: manual` leaves starting the bot to the owner" twice in the branch (the preceding clause and the verbatim reply). Applied verbatim as required; reviewer may trim the first.

## Invariant check
Rules agree across agents: file, drive, guide now consistent. Others unaffected.

## Unverified assumptions added: none. Out-of-scope findings: none.

Status: needs_review
