# ENG-148 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-148-drive-loop-lock-fd-not-leaked-to-claude.md

Summary: Bug, scripts, ~5 LOC, Risk standard, no dependencies, On merge none. Cause: `run_claude` in scripts/drive-loop.sh launches `"$claude"` with fd 9 (the loop flock) open. Both callers go through it, so the discovery session leaks fd 9 too (the backlog asked to check this). The discovery flock fd 8 is already closed on that call and released before pass 1, so main passes do not inherit it. Other children (lock.sh, next.sh, discovery.sh due, python summarizers) are short-lived; the renewer already closes 9. Fix: close 9 inside `run_claude`. Criteria: regression test using the existing `linger` stub step, for a main pass and for the discovery session, asserting the loop lock is takeable while the lingering process is alive; existing tests keep assertions.

Diagrams: none (single-component).
Open questions: none.
Overlap with existing tickets: none found.
Lint: ticket-lint with --graph and --spec exits 0 (Invariants line fixed to name "Merging stays gated"). Risk standard, so no low-ticket self-check list.
Docs: `docs/guide.md` Manager locks and the footer label covers the feature; no statement becomes untrue.
No scratch checkout was made.
