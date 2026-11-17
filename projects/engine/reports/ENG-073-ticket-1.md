# ENG-073 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-073-allow-rules-prompt-called-scripts.md (lint clean)

Summary: Chore, component scripts, ~25 LOC, no dependencies, Risk standard (permission surface), On merge none.
Decision per script, read at origin/main (local main is 11 commits behind; the test file exists only there):
- next.sh, fold-knowledge.sh, discovery.sh (due and record): base group. Read-only or state-dir writes the base already grants.
- question-bot.sh: base rule for `start` only (the one subcommand prompts call; manage already degrades gracefully when denied). Other subcommands stay unallowed.
- push.sh: the one deliberate omission from base, now opt-in under `--with-prs` (remote-mutating, arbitrary git args incl. force and delete; pairs with `gh pr create`).
- init-state.sh, allow.sh stay exempt unchanged; the five gap entries are removed from the exempt table.
Scope includes allow.sh header comment, a new test of base vs `--with-prs` output, init.md Permissions, the manage.md Auto-merge denial paragraph, and a CHANGELOG entry. Prefix-check note is left out.
Diagrams: none required. Open questions: none.

Notes for the manager:
- The push.sh-under-`--with-prs` and question-bot-start-in-base calls are my judgment from the evidence; the owner may want push.sh in base instead (a one-line change).
- Scope touches commands/init.md and commands/manage.md beyond the files the task listed, because they list the `--with-prs` group and would become incomplete.
- Pre-existing inconsistency, out of scope: manage.md says `--with-merge` adds the `checks-evidence.sh` rule, but allow.sh already has it in the base group.
- No overlap with open tickets checked beyond the ticket list tail (ENG-067 to ENG-071); no scratch checkout made.
