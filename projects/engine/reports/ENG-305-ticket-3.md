# ENG-305 ticket report (re-spec 1)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-305-port-question-bot.md`

## Summary

This re-spec covers "Port question-bot.sh to question-bot.py, with its model and the systemd unit rewrite". It is a Feature in M7, component `scripts`, risk high, about 380 LOC. It depends on ENG-264, ENG-266, and ENG-268, all integrated. I re-read `scripts/question-bot.sh` at the fetched `origin/main` to fix the order of `start`'s exits:

- `start()` first calls `boards_list`, which exits 1 when there is no settings file or no registered boards.
- Next comes the `--only` refusal, which exits 1 whenever a unit file is installed.
- Only after those does the `running` and signature check run.

The rewrite step goes between the refusal and the running check, so none of the three exits rewrites. I folded in all four spec-gate-2 gaps:

- **Scope 4** states that order. It also says a running bot whose signature matches still gets a stale unit rewritten before `start` prints `running`.
- **Scope 3** says how the lock is kept:
  - The lock descriptor is passed to each bot child (for example with `pass_fds`).
  - `run` makes the descriptor inheritable before `os.execv`, which would otherwise close it and free the lock.
  - The wrapper is not a subcommand. It runs as an interpreter `-c` program whose command line carries `bot/run.py`. This follows the spec-gate note about the argument space, and keeps `bot_pid`'s `/proc/<pid>/cmdline` check working, which an in-process fork would break.
- **Scope 5** has the `LostLockCase` shim use the same mechanism as the model's lost-lock transition (for example a stub `uv` or `venv` that `ensure_venv` reaches in both impls).
- **Four new criteria**, tagged `(respec 1)`:
  - the rewrite inside the unit, on `forget` with boards left, and with a running matching bot;
  - the three exits that start no bot leave the unit untouched;
  - `run` holds `bot.lock` across the exec;
  - after the wrapper alone is killed, the lock stays held while the bot child lives and no second bot starts.

Smaller fixes:
- The LOC estimate now says "seven subcommands" (it said nine).
- I dropped the `pass_fds` item from Unverified assumptions, because a criterion now tests it for real.
- I added the word "new" on the Scope lines that name `question-bot.py`, which clears the lint `path` errors.

Callers: a fresh `git grep question-bot.sh` (outside `migrations/`) at `origin/main` finds the same sites Scope already lists. The re-spec adds no new name that a doc or test would need to change.

## Diagrams

The read/act/record flowchart from the first write is unchanged. It still matches: the rewrite decision comes after the argument and board load and before the "as today" branch.

## Open questions

none

## Overlap

`ticket-lint.py --graph` still warns `sibling-overlap` against many M7 port tickets (ENG-269 to ENG-312). The shared files are hubs:
- `commands/upgrade.md`
- `tests/acceptance/test_allow_coverage.py`
- `README.md`
- `references/manage/*.md`
- `test_load_budget.py`
- `docs/guide.md`
- `scripts/control.py`
- the token `origin/main`

ENG-305 edits only the `question-bot` lines and cases in those files: the allow-rule sentences, call lines, and test cases that name `question-bot.sh`. Those are disjoint from the other ports' lines, and the first ticket write explained the same. The warnings stand. No lint errors remain.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-305-port-question-bot.md
risk: high
questions: 0
