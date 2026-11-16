# Research 1: owner questions for ENG-050 and ENG-051 (depth: frame)

Source: Open questions in tickets ENG-050 and ENG-051. Nothing new gathered; no web. Items are drafted, not filed.

## Item 1 (ENG-050)

question: Remind you about leftover worktree folders on every cleanup pass, or only once?
kind: decision
blocks: ENG-050
options: A) Every pass until fixed: a repeat line each time, no extra state to store | B) Once only: quieter, but needs a marker file and a forgotten fix stays hidden
recommendation: A: it matches how the existing "kept" lines repeat, and it adds no file to keep in sync
body:
Only you can settle how noisy the reminder should be; the fix for stale folders in the code repo waits on it.
- The factory leaves old worktree folders in the code repo's `.git/worktrees`. In the sandbox they are read-only, so every fetch shows an error until you run `git worktree prune` in a normal shell.
- The cleanup step will print one line with the count and the exact prune command. It never prunes by itself.
- A: the line shows on every cleanup pass until you prune. B: it shows once, then stays silent even if you have not pruned.

## Item 2 (ENG-051)

question: Turn on automatic state upgrades in repos that already exist?
kind: decision
blocks: ENG-051
options: A) Off for existing repos: you opt in, new repos get it on | B) On for existing repos: drives upgrade state unattended right away
recommendation: A: a drive then changes and commits your state only after you opt in; the cost is one setting to flip
body:
Only you can decide how much a drive may change your repo's state files without you present; the auto-upgrade feature waits on it.
- The feature lets a drive apply pending state upgrades itself, commit them, and push if state pushing is on. Today you run the upgrade by hand and it refuses to run during a drive.
- New repos will get the setting on by default (per the issue).
- A: an upgrade step adds the setting as off to existing repos, so nothing changes until you turn it on.
- B: the step adds it as on, so the next drive after a plugin update upgrades and commits state on its own.

## Item 3 (ENG-051)

question: Upgrade steps with no "safe to run unattended" label: assume they are safe?
kind: decision
blocks: ENG-051
options: A) Treat unlabeled as safe: no edits to the 6 old upgrade steps; they stop themselves if they need you | B) Label the 6 old steps "safe" by hand: explicit, but 6 more files change
recommendation: A: the shell steps already stop and ask for a normal shell, and the markdown ones are plain config edits
body:
Only you can weigh the risk of an unattended upgrade; the auto-upgrade feature waits on it.
- New upgrade steps will carry an "unattended: yes or no" label. The 6 existing ones (001 to 006) have none.
- A: a missing label counts as yes. Shell steps stop themselves and hand you a command when they need a normal shell. Steps 002, 003, 004, 006 are plain config edits.
- B: add "unattended: yes" to all 6 files. Same behavior today, but a future unlabeled step could not slip through as safe.
- Neither option changes what a step does, only how the drive reads a missing label.

## Unknowns
- Item 3 claim that 002, 003, 004, 006 are plain config edits comes from the ticket; not re-verified at frame depth.
- Item 2 default-on for new repos is from GitHub issue #85 as quoted in the ticket; not re-read.

## Sources
- /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-050-stale-worktree-admin-dirs-fetch-gc.md:44
- /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-051-auto-upgrade-state-in-manager-pass.md:69-70
- /home/choin/git/code-factory/templates/QUESTIONS.md (item rules)
