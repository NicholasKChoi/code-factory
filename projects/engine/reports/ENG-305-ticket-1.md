# ENG-305 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-305-port-question-bot.md

## Summary

"Port question-bot.sh to question-bot.py, with its model and the systemd unit rewrite". Feature, M7, component scripts, risk high, about 380 lines of business logic, Depends on ENG-264, ENG-266, ENG-268. Criteria cover:
- the model: `kind` `loop`, exits 0/1/4/5, a coverage list of cases, and teardown by group kill with a recorded mutation;
- the four systemd unit rows, plus unreachable systemctl (exit 4);
- the wrapper restart loop, and `start` returning while the wrapper keeps running in its own session;
- `stop` sending a catchable signal to the whole group (a bot that traps `TERM` finishes);
- interoperation with a bot the archived `.sh` started (same signature, same lock);
- state under the XDG state dir regardless of `TMPDIR`;
- messages naming `.py`;
- caller and doc edits, the lost-lock test shim, and the usage comparison.

Owner answer Q1: no script or parser reads a line naming `question-bot.sh`. The hook reads only `not running`, and `await_login` reads `logged in as` and `bot exited with`. So the ticket changes the messages and needs no both-forms parser. `control.py`'s short-form text and `test_control.py` change to `.py`.

## Diagrams

One Mermaid flowchart (read/act/record) of the `start` path with the unit rewrite branch.

## Open questions

none

## Judgment calls for review

- "Foreign path" is read as any `ExecStart` path other than this plugin's own `<root>/scripts/question-bot.sh`. Only a missing own-root `.sh` is rewritten. A plugin moved to a new root therefore keeps its stale unit, as the design says.
- Unreachable systemctl with a stale unit: the design says "as today (exit 4)". Today's line is `systemctl --user restart`, which would fail on the dead `ExecStart`. The ticket prints a `normal-shell:` line with `python3 <abs>/question-bot.py install-service` and writes nothing.
- The rewritten unit uses the calling session's `PATH`, as `install-service` does.
- `LostLockCase` shims `setsid`, which has no Python equivalent. The ticket keeps its assertions and leaves the new mechanism to the implementer.
- The 10 s restart wait is not made configurable; the test observes the log line.

## Overlaps

- Lint `sibling-overlap` warnings against ENG-269..289 and ENG-307 stand. Nearly all are hub files (`commands/upgrade.md`, `docs/guide.md`, `test_allow_coverage.py`, `test_load_budget.py`) or doc and test lines the plan leaves to the rebase agent.
- Non-hub files shared: `bot/run.py` (a docstring and a comment, versus ENG-289's `DRIVE`/`LOCK` change), `scripts/control.py` and `tests/acceptance/test_control.py` (different lines from ENG-289), and `hooks/register.ts` (named, not edited). I added no edge, following the plan's edge rule; the rebase agent resolves mechanical conflicts.
- Lint also warns that `question-bot.py` is not at origin/main in three Scope lines. It is the new file.
- No overlap with a ticket that deletes or replaces code this one changes.

## Self-check

Risk is high, so spec-gate runs the items; I ran none. Lint (`ticket-lint.py --graph --spec`) reports no errors. I ran no mutation check: the model and test files do not exist yet, and the mutation criterion is for the implementer.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-305-port-question-bot.md
risk: high
questions: 0
