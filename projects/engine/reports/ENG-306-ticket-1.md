# ENG-306 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-306-port-retro-gather.md`

## Summary

"Port retro-gather to Python", component scripts, Type Feature, Milestone M7, Risk standard, Depends on ENG-264, ENG-266, ENG-268, ENG-271.

- **Size.** LOC estimate is 50 of new logic. The embedded heredoc (about 950 lines) moves verbatim into the module body. `retro-gather.sh` is not in `criticalPaths`. No `strongModelTriggers` item applies to the new logic. The moved code is not counted toward the 250-line trigger.
- **Scope.** The scope follows the port recipe in four steps:
  - A model with its test, passing on the live `.sh`. It covers the window-start forms, `gather` exits 0 to 4, and `record`, `due`, `trigger` and `handoff` outcomes.
  - `scripts/retro-gather.py`. The scripts dir comes from `os.path.dirname(os.path.abspath(__file__))`. Messages name `.py`. Children keep EOF on stdin.
  - Caller switches, listed below.
  - Delete the `.sh`.
- **Callers switched.** The `.sh` has no shell or Python caller. The sites are prompt call lines and mentions in `agents/retro.md`, `commands/manage.md`, `commands/upgrade.md` (its check list), `pipelines/`, and `references/manage/drive.md`. Two comments in `templates/` also change, along with `test_retro_gather.py`. That file's copy list now holds `retro-gather.py`, `pr-comments.py`, `mdtable.py` and `plugin.py`. Its bash `Popen`/`run` calls move to `sys.executable`. `AllowRuleTest` moves to `allow.py` and the `python3` rule.
- **Q1 (callee names in messages).** I searched for lines of other scripts that name `retro-gather` with an extension, and for parsers of them. None exist, so no parser change is needed.
- **Criteria.** There are 15. They cover the model's coverage of every exit, the window-start rules, the pin, SIGTERM exit 4 with no survivors and the reap order, open stdin, finding sibling files by location, `pr-comments` through the resolver, the other subcommands, messages naming `.py`, the full suite, and prompt text.

## Diagrams

None. The ticket says "no diagram required".

## Open questions

none

## Overlaps and lint

- No overlap with any ticket that deletes or replaces the code this ticket changes.
- `ticket-lint.py --graph ... --spec` exits with no errors.
  - Earlier errors were fixed. The `No owner answer is lost` invariant is now named, because `bot/board.py` is in Scope. The new `scripts/retro-gather.py` is marked as new.
- It still prints `sibling-overlap` warnings against ENG-269, 270, 272 through 289 and 307. They stand for these reasons:
  - Most shared names are hub files (`commands/manage.md`, `commands/upgrade.md`, `references/manage/drive.md`, `allow.py`). The plan says the rebase agent resolves those, and each sibling edits different lines.
  - `pipelines/milestone.md` is a one-line name change.
  - `plugin.py`, `mdtable.py` and `bot/board.py` are only copied into the test's fake plugin dir or read.
  - `checkpoint.json` is a fixture file.
  - `retro-gather.sh` and `retro-gather.py` appear in no other ticket's Scope.

## Notes for the manager

- `BACKLOG.md` names `scripts/retro-gather.sh trigger` in one item. It is state, so the ticket tells the implementer not to edit it. The owner may want it updated.
- ENG-271 edits the `pr-comments.sh` mention in the `retro-gather.sh` header. This ticket reads that end state, so the docstring already has `.py` for it.
- Spec-gate self-check was not run (the risk is standard).

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-306-port-retro-gather.md
risk: standard
questions: 0
