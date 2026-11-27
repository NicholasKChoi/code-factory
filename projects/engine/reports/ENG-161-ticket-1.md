# ENG-161 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-161-log-names-seconds-exclusive.md

Bug, scripts, ~30 LOC, standard risk, no dependencies, Source GitHub issue #219. Run log (commands/manage.md) and drive log (scripts/drive-loop.sh) get a seconds-resolution name and no-clobber creation with a distinct-name fallback.

Key finding beyond the issue: the name is parsed. scripts/control.py DRIVE_LOG and scripts/drive-cost.py LOG_NAME accept only a 4-digit time, so seconds-named logs would vanish from `Last drive:` and the cost window. Both are in Scope and accept both forms. Readers of run-*.md (merge.sh, stale-body.sh, checks-evidence.sh, manage.md, retro.md) use globs and name order; mixed old and new names still sort chronologically, so they are unchanged.

Diagrams: none. Open questions: none. Overlap with other tickets: none checked beyond TASK-GRAPH lint (passes, exit 0). Docs line names docs/guide.md and commands/manage.md Run log. No scratch checkout made. Mutation criteria: none that name a command.
