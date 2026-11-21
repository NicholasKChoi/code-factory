# ENG-119 spec gate (report 2)

**Verdict: READY**

ticket-lint at origin/main: no errors, no warnings.

Checks:
- Grounded: `commands/manage.md` `### Re-spec route` exists. The paragraph "Then re-spec it with the findings" runs to the `ticket-lint.py` format-fix sentence, as the ticket says. `pipelines/standalone.md` `## ticket` holds the filing rule ("including the debug CONFIRMED launch and a re-spec"). `pipelines/debug.md` already points at it. `agents/ticket.md` reports the section on a Bug re-spec with `Docs: none`.
- Criteria are prose-only and observable by reading: names the standalone.md step, covers both SendMessage and relaunch, and does not restate the bullet format. No search criterion over code. No tests depend on the change.
- Invariants: "Rules agree across agents" is named and the criteria support it.
- Risk `standard` is right: prose only, no criticalPaths symbol, no strongModelTriggers.
- Docs: scope item 2 greps manage.md and pipelines for conflicting statements. My grep found the section named only in agents/ticket.md, debug.md, and standalone.md, with no conflict at base.
- No throwaway overlap: ENG-117 (in_progress) edits other manage.md sections (lock, board, load state), which the ticket marks out of scope.
- On merge `none` is correct. Unverified assumptions `none` is correct.

Notes (non-blocking):
- Re-specs are also launched from the Owner answers section (Affects one ticket, designer pass). Those re-specs go through the same route, so a pointer in Re-spec route covers them. The implementer may mention this in the sentence.
