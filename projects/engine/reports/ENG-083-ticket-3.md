# ENG-083 re-spec 1 report

File: projects/engine/tickets/ENG-083-ticket-lint-invariants-none.md

Folded in the four non-blocking gate notes:
1. Glob criterion now lists concrete match and non-match cases (`dir/**`, `scripts/*.sh`, `scripts/*state*.sh`, `?`, literal `.`).
2. Scope states that any backticked path counts, including one mentioned as unchanged, and that only the Out of scope marker excludes. A criterion covers it. The ticket's own unit-test mention is no longer backticked, since it would match `bot/**`.
3. Scope and a criterion say older `Invariants: none` tickets are not retro-fixed.
4. Scope and criterion 3 say tokens containing spaces never match a glob.

Appended `## Re-spec 1 - 2026-11-17`. Criteria tagged `(respec 1)`. ticket-lint passes (exit 0). No open questions, no diagrams. Status stays READY.
