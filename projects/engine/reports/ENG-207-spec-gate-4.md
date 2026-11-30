# ENG-207 spec-gate report 4

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-207-taken-leftover-pid-reuse.md`. Read at `origin/main` after `git fetch`.

Lint: `ticket-lint.py` exit 0, no errors or warnings.

## Notes

- Grounding holds. `pid_running`, `leftovers`, `take`, `recover`, `take_request`, `request_loop`, `TAKEN`, and the module docstring exist in `bot/run.py`. `RequestLoopTest` helpers (`leftover` at test_discord.py:992) and `TakeRequestCase.leftover` (test_take_request.py:104) place pid-only names, so both are named in Scope.
- All five gaps from report 2 are closed:
  - The acceptance file is in Scope.
  - Criteria 6 and 7 run the real lookup, with the last-`)` parse named.
  - Criterion 5 names the recoverer cases.
  - Scope states the pid-only fallback at take time.
  - Scope states the identity part's shape and the malformed-name handling.
- The existing tests are covered by Scope's rule. Their pid-only names still resolve as before: the dead-pid cases, the live `sleep`, pid 1, the faked-`os.kill` own-pid case, and the `.abc.taken` name. The two hooks that match `.endswith(".taken")` still match the new name. No test asserts the exact `<pid>.taken` taken name for the bot's own take.
- Docs: the `bot/run.py` docstrings and the acceptance docstring and DRIVER comment are in Scope. A search of `docs/`, `commands/`, `agents/`, `references/`, and `pipelines/` found no other text on the pid rule.
- Hotspots, each with a failing test:
  - The comm-field parse (criterion 6).
  - Same identity versus different identity in the sweep (criteria 1, 5, 7).
  - Unreadable identity treated as live (criterion 2).
  - The pid-only fallback at take time (criterion 3).
  - A malformed name that stops the sweep (criterion 4).
- Non-blocking: criterion 6 needs the `/proc` and `ps` readers to be separately callable on Linux. Scope does not name the seam, so the implementer picks one. A test only needs to reach each reader directly.
- Non-blocking: the Depends-on list includes ENG-187, ENG-195, and ENG-198, which are not integrated. They look like file-overlap dependencies from the graph. If they are not needed, they only delay the ticket.

## Verdict
verdict: READY
