# ENG-128 ticket report (3), re-spec 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-128-question-bot-start-unreachable-and-manual.md

## Summary

"question-bot start reports an unreachable service once, and honors questionBot: manual". Component scripts (it also touches commands/manage.md, templates, migrations, docs). Risk is now `high`. LOC estimate 115. Depends on none. Code read at origin/main.

The criteria cover these cases:
- exit 4 when the service is unreachable, both with no bot running and with a stale bot running
- a disabled but reachable unit still starts the bot's own copy
- an enabled unit restarts through systemctl
- the running-and-matching check stays ahead of the reachability check
- `--respect-manual` with manual, auto, a missing PROJECT.md, a missing field, and no option, with the field read from the board's directory
- the usage output is not cut off
- a migration 010 test with insert, fallback, idempotence, no-other-line, and no-projects cases
- template and stateVersion
- the manage.md Bot and Handoffs wording
- lint, unit, and acceptance

## Gaps folded in (spec-gate-2)

1. Probe: "unreachable" now means `systemctl` is missing or `systemctl --user show-environment` fails. This is the same probe `install_service` uses at the base. A new criterion covers the reachable but disabled case (the bot starts its own copy, no exit 4). The cases where `INVOCATION_ID` is set, and where the unit is disabled and a bot runs, keep today's behavior. `service()` stays the same for `stop` and `forget`.
2. Risk: changed to `high`.
3. Migration test: migration 010 is now `migrations/010-question-bot-mode.sh` (shaped like 008). An `.md` migration is agent prose and cannot be tested. The criterion names its cases: inserted after the maxOpenQuestions block's last comment line, fallback after driveOnAnswer, fallback after questionBoard, an existing line untouched, a second run byte-identical, no other line changed, no projects exits 0, and the header lines. The stateVersion criterion now points at the existing check in `test_task_clones_migration.py` (template stateVersion equals the highest migration number).
4. Handoff timing: on exit 4 the Bot step puts the command under Needs you and logs no `issue:`. Final summary step 4 files it as a handoff in a drive pass when `questionBoard` is true, and the existing skip-if-open rule stops re-filing. Mode `drive` Handoffs gains this kind. I dropped the "denied call" case: a denied call prints no command to file, so it keeps today's handling.
5. Usage range: Scope requires the `*)` arm to print the whole header. A criterion requires the no-argument usage to name `--respect-manual` and exit 4.
6. Option named: `start --respect-manual <QUESTIONS.md>`, with the option before the board. The existing allow rule `question-bot.sh start *` covers it. Without a board path it is a usage error.

Non-blocking notes I also folded in: the guide.md step 3 sentence ("every mode but `status` starts the bot") is in Scope; the README needs no edit; no existing test pins the old exit 1.

## Type

The type stays Chore. The ticket template says "a Feature never is" Milestone none, so Feature is not allowed on a standalone ticket. Chore still fits badly because this changes an exit code and adds an owner-set field, and Context says so. If the manager wants a type that matches, the choices are Bug (always standalone; it would then need a `Docs:` line, `docs/guide.md` Answering questions from Discord, and regression tests that fail at the base, which the criteria already describe) or a milestone Feature.

## Diagrams

One Mermaid flowchart, because the change crosses components. It shows the manage.md Bot step and `question-bot.sh start` (the arguments and exit codes passed between them), PROJECT.md, `systemctl --user`, Final summary step 4 filing to the board, and the migration writing PROJECT.md.

## Open questions

none

## Overlap

None. No other open ticket adds a migration or touches `question-bot.sh`; ENG-112 and ENG-113 mention it only in passing.

## Lint

`ticket-lint.py --graph --spec origin/main` printed nothing and exited 0. The spec-gate 1-15 self-check was skipped because the ticket is `high` risk, so spec-gate runs on it. No scratch checkout was made.
