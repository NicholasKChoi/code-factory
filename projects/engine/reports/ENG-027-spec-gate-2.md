# ENG-027 spec gate 2

Verdict: NEEDS_SPEC

Read at origin/main: agents/tech-lead.md ("PR body", steps 4-6), agents/ticket.md (Explore, RCA bullet), templates/ticket.md, pipelines/debug.md, commands/manage.md, ENG-007/ENG-027/ENG-028 tickets. Ran scripts/ticket-lint.py on ENG-007 and ENG-028: exit 0.

Spec-gate-1 gaps 1-7 are all closed by re-spec 2 (tie rule, scan of all tickets/, last line of Summary, stacked-PR assumption, no standalone exception, template comment, observable criteria text).

## Gaps

1. Header, `Source` - ENG-027's own `Source` is `GitHub #46; discovery standalone 2026-11-15`. Scope's Matching rule says `GitHub #46` is not an issue reference, so under the rule this ticket adds, its own PR carries no `Fixes #46` and issue #46 stays open: the bug the ticket fixes recurs on itself. An implementer or tech-lead would either follow the rule (issue unclosed) or hand-edit the body. Proposed fix: change the header to `- **Source**: GitHub issue #46; discovery standalone 2026-11-15` (matches ENG-007/ENG-028 form; ticket-lint only checks field presence).

## Notes (non-blocking)

- "Directly or transitively through `Depends on`": say whether a chain through a ticket that names no issue counts (A depends on X, X depends on B; X names no issue). Suggest: yes, follow `Depends on` through any ticket, so B is not the carrier. Otherwise two implementers read it differently.
- Criterion "the PR description lists the greps run" is process, not observable in the files; fine, but the greps themselves (agents/, commands/, pipelines/, templates/ for PR-body and `Source` statements) found, at origin/main, only tech-lead.md "PR body", agents/ticket.md:48, and pipelines/debug.md:28 (names the RCA path as Source; consistent with the new text, no edit needed).
- tech-lead.md step 4 opens new PRs with `--base <dependency branch>`; the retarget assumption is now listed under Unverified assumptions, so a Preview check for it (issue closed after merge) will be generated.
- Risk standard, Invariants, On merge none, no schemaLibrary, no diagrams, no migration, LOC ~30, and no overlapping open ticket: all correct.
