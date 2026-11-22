# ENG-136 spec-readiness gate (report 2)

Verdict: READY

ticket-lint (graph, spec, origin/main): no errors, no warnings.

Checked against origin/main and ENG-135's ticket file:
- Grounded scope: `bot/run.py` has `DISCOVERY`, `DISCOVERY_CHECK`, `discovery_projects`, `discovery_loop`, the one `start_up` line, and the two docstring clauses (module docstring line 15, `start_up` docstring). `asyncio` and `intake` stay used by other code. `DiscoveryProjectsTest` and the `discovery_loop` patch, `"discovery"` call entry, and `len(tasks) == 2` exist in `bot/tests/test_discord.py`. No other reference to the removed names in `bot/`, `tests/`, or `scripts/question-bot.sh`.
- Doc targets exist: `docs/guide.md` `CRON` node (line 87) and the hourly sentence (line 268); `pipelines/discovery.md` watermark sentence (line 15). ENG-135 Scope explicitly leaves exactly those three for this ticket, so no overlap or throwaway work.
- Matches design/M3.md: the `bot/run.py` row, the M3.3 row, and the "discovery schedule" Behavior rows. Depends-on ENG-135 is in the graph.
- Risk standard is right: not a critical path, and the change is removal only. Invariants, On merge `none`, no migration, no new input or external assumption, and no rule exceptions added.
- Criteria are behavioral (startup task set and order). The test list is hedged with "expected", and the rule is "every other test keeps its assertions".

Notes (non-blocking):
- After this change a bot-only repo with no answer, no `/drive` request, and no restart runs discovery only at boot. The design states this ("the bot has no timed trigger"), so it is intended. The guide rewrite should drop "so discovery keeps running with no terminal open".
