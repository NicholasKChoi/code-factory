# ENG-140 ticket (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-140-drive-and-file-respect-question-bot-manual.md

## Summary

ENG-140 "drive and file honor questionBot: manual when they start the bot" (Bug, component commands, Milestone none, Risk standard, ~20 prose lines, Depends on ENG-128). Re-spec folds in reports/ENG-140-spec-gate-2.md Gap 1 and its note on search scope:

- Scope (drive.md and file.md exit 4 branch) now states how to tell a skip from a start: exit 0 with a stdout line starting `skipped:` is a skip (the prefix `scripts/question-bot.sh` start prints at the ENG-128 tip, `skipped: <path>/PROJECT.md sets questionBot: manual, so the owner runs the bot`, verified there); any other exit 0 is a start. A skip reply omits the `control.py` stdout (the normal-shell fallback) and says the request waits for the owner's bot. A start and every non-zero exit keep today's handling.
- Scope's search and criterion 3 now cover the same paths: `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, and the `templates/PROJECT.md` comment. Scope records that `init.md`/`upgrade.md` name `question-bot.sh start` only for permission rules, and that the `manage.md` Bot command without the option is the one the owner runs from a normal shell (manage.md is out of scope).
- Criteria 1-3 are tagged `(respec 1)`; criterion 1's scenario names the `skipped:` test and the omitted stdout, and criterion 2 defines the `auto` case as exit 0 with no `skipped:` line.
- Added `## Re-spec 1 - 2026-11-22`. No branch work existed.

Criterion check: the criterion 3 search over those paths at origin/eng-128-question-bot-start-unreachable-and-manual finds the statements Scope says to fix (docs/guide.md file/drive paragraph, templates/PROJECT.md comment) and nothing in agents/, pipelines/, references/.

Diagrams: none (single component, outside the control loop).

Lint: `ticket-lint.py --graph --spec origin/main` exit 0, no warnings. The spec-gate self-check is skipped because the ticket is `standard`, so spec-gate runs on it.

Open questions: none. Overlap: none beyond the Depends-on ENG-128.
