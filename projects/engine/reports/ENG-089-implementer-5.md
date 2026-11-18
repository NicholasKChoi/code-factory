# ENG-089 implementer report

- Branch eng-089-tech-lead-reachability-check, tip 369b56160cc0edd815ef9327642ffc03eff91428, base 1d2460b872553af1fedc81dca956c41e92dcb9bb.
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-089-tech-lead-reachability-check

## Files
- agents/tech-lead.md: producer rule under "Flag only these"; entry form under "Blockers found".
- CHANGELOG.md: Unreleased entry.

## Prose-only Bug-style record (Chore, prose only; no tests)
Base prose (agents/tech-lead.md @1d2460b): "- A correctness bug with production impact." No reachability requirement, so a NaN claim on a key no producer emits permits `NEEDS HUMAN REVIEW`.

Changed prose:
"A correctness-bug blocker must name a producer of the claimed bad input: production code that can supply it (a caller or data source reachable in production, in the diff or the base), cited by file and symbol. A test is not a producer on its own; it counts only when it drives the input through a production entry point, the same caller or data source a user or job would hit, not when it calls the function directly with an input production never builds. A claimed bad input with no cited producer is a non-blocking note in your report's notes: it does not trigger `NEEDS HUMAN REVIEW`, does not withhold the push of the stacked drafts, and is not a Review focus entry, so it never becomes an untested hotspot or a `NEEDS_SPEC` item. This applies to the correctness flag only; the other flags keep their conditions."

Scenarios: no producer emits the key -> non-blocking note; cited producer emits it -> blocker naming it (entry form requires it, "an entry without one is not reported"); a test calling the function directly -> not a producer; a test through the production caller -> counts.

"Blockers found" changed: "For a correctness category, `what` includes the producer (file and symbol) of the bad input; an entry without one is not reported."

## Doc claims
Each sentence above is true of the prose itself; the report's "non-blocking notes" slot already exists in "Report back".

## Other docs
grep of agents/, commands/, pipelines/, docs/, README.md for "correctness bug" and the entry form found no other statement; nothing changed. Other flags and the low-risk fast path untouched.

## Checks
No code, codegen, build, lint, or tests apply (prose only); none run. Mutation checks: none (no tests). Invariant check: Rules agree across agents upheld (grep found no conflicting statement); Merging stays gated upheld (only narrows blocking, no gh call). Unverified assumptions added: none. Out-of-scope findings: none.

Status: needs_review
