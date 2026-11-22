# ENG-130 spec-gate (report 2)

Verdict: NEEDS_SPEC

ticket-lint: no errors or warnings.

## Gaps

1. Grounded scope / Correct as written (item 1, 13) - Scope says the SHA is "the full commit the agent read the file at (the origin/<baseBranch> tip, or the dependency branch tip it read)". `agents/research.md` has no read ref today: it has no Setup, no fetch, and at `frame` depth gathers nothing new (takes options from the source the manager passes). An implementer following the new prose has no way to get a SHA, or to know the cited line number matches that SHA. The agent may have read a stale main-checkout working tree, so a permalink could point at the wrong line. Proposed fix: have the rule say how the link is built. Resolve the SHA with `git rev-parse origin/<baseBranch>` in the code repo (after `git fetch`). Build a permalink only for a line the agent saw at that ref (e.g. via `git show <sha>:<path>`). Any other citation (frame-depth line copied from the source, a line read from a working tree, a dependency branch tip not on origin) stays plain `path:line`. Name the ref in the rule so the criterion can be traced (criterion 3).

## Notes

- Criterion 3 is satisfied by a reviewer tracing the prose; fine for standard risk. With the fix above, the traced example should include a case that falls back to plain `path:line`.
- Each permalink is roughly 100 characters and counts against Discord's ~1900-character cut in QUESTIONS.md "Answerable as is". Consider one clause in the rule: cite at most the one or two lines that decide the question. Discord may also expand bare URLs into link previews (bot/ out of scope; not blocking).
- Rule exceptions (item 17): the new "stays plain path:line" exceptions sit against the rule in `agents/research.md` lines 39 and 58, which the ticket edits. The "no file or function names" rule in `templates/QUESTIONS.md` is also read by the debugger (`agents/debugger.md:68`), which is declared out of scope. The ticket reconciles this as an optional pointer; acceptable.
- Docs grep (`path:line`, permalink) across agents, commands, references, docs, README, templates finds only `agents/research.md`; no doc edit needed.
- Other items (open questions, invariants, contracts, size, diagrams, On merge, risk, input validation, unverified assumptions): no gaps.
