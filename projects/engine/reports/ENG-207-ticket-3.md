# ENG-207 ticket report 3 (re-spec 1)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-207-taken-leftover-pid-reuse.md`

## Summary

ENG-207, "Recover a dead bot's taken drive request even when the OS reused its pid" (Bug, bot, risk high, ~70 LOC, was 40). This re-spec takes in all 5 spec gaps from `reports/ENG-207-spec-gate-2.md`. The code was read at `origin/main`, which already includes ENG-191.

- Gap 1 [mechanical]: Scope now names `tests/acceptance/test_take_request.py` `TakeRequestCase` under the same rule as `RequestLoopTest`. Existing assertions stay, and the setup changes only where the name shape forces it. The file is also where the unpatched cases go. Its module docstring and `DRIVER` comment are added to the docs made untrue. The wrong search parenthetical is corrected: the search covered docs, commands, agents, references, pipelines and the tests. `tests/acceptance/test_run_pass.py` matches only an unrelated "taken name".
- Gap 2: two criteria were added:
  - The real identity lookup, with nothing patched, is tested on both the `/proc` reader and the `ps` reader, both run on Linux. The cases are: two reads of one process are equal; two processes started further apart than the source's resolution differ; a process whose name holds a space and a `)` parses correctly. The test fails if the parser finds the start time from the first `)` instead of the last.
  - A real bot is tested with two real processes: a leftover on a live `sleep`'s pid with a foreign identity is recovered, and one with the sleep's own identity is left alone.
- Gap 3: the old "both roles" criterion now names its two cases. (a) A dead recoverer's own taken file, whose pid now belongs to a process with a different identity, is recovered. (b) The same file is left alone while that recoverer still runs.
- Gap 4: when the bot cannot read its own identity at take time, it writes the pid-only name. The take does not fail and no placeholder identity is written. A new criterion covers this.
- Gap 5: the identity part must be one non-empty segment of ASCII letters and digits, made by one encoding on every platform. The name form is `<request>.<pid>.<identity>.taken`. A name with a malformed identity part, or with extra `.` segments, is skipped and logged. A criterion tests this.

Other fixes from my own check: several criteria described a case that already holds at the base, which spec-gate item 13 would flag:
- the same-identity case
- the unreadable-identity case
- the pid-only case
- the malformed-name case

Each is now paired in one test with a case that fails at the base: a recovered foreign-identity or well-formed leftover. The old criterion 2 is folded into criterion 1. The Evidence section now cites `origin/main` and the acceptance tests. The Unverified assumptions field now gives the resolution of each source, and says the `ps` source on macOS and BSD is not run by any test. I confirmed `ps -o lstart=` and `/proc/<pid>/stat` both work on this Linux host.

Diagram: the state diagram is updated with the pid-only fallback, the unreadable or pid-only live cases, and the Skipped state for names that do not parse.

Open questions: none.

Overlap: none. `ticket-lint --graph` first warned `sibling-overlap` with ENG-202 on `README.md`. ENG-207 named the readme only as a place it had searched, not a file it changes, so I reworded that line and the warning cleared. Depends on is left as the manager set it. ENG-187 (needs_review), ENG-195 (tested) and ENG-198 (needs_spec) touch none of `bot/run.py`, `bot/tests/test_discord.py` or `tests/acceptance/test_take_request.py`. If they are listed only for ordering, they hold the ticket back for no file reason (spec-gate note 2).

Lint: `ticket-lint.py --graph --spec` exits 0 with no output. This ticket is `high` risk, so I did not run the self-check; spec-gate runs it. The searches behind items 2, 11 and 17 were done, and their results are listed in Scope.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-207-taken-leftover-pid-reuse.md
risk: high
questions: 0
