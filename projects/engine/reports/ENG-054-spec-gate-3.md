# ENG-054 spec gate 3

Verdict: NEEDS_SPEC

Read at origin/main f774eaf plus the ENG-053 checkout tip (worktrees/eng-053-..., diff on commands/manage.md only). Gate 2's two gaps are closed: reasons compare by class (SHA, bound, exit code, wording ignored), and "still open" names its records and tie-break. Quotes match base plus ENG-053 (Auto-merge "keeps its current state (a draft stays a draft, a PR already ready for review stays ready); list it under Needs you with the reason", step 5, step 3 "never open" sentence, Final summary stale-body sentence). The class list agrees with `scripts/checks-evidence.sh` output lines (no current head / checks still pending / ci-wait.sh exited N / no logged babysit GREEN) and the Auto-merge condition order. Invariants, Risk high, On merge none, Unverified assumptions none, diagrams, docs hits, input validation: fine.

## Gaps

1. Scope, repeat rule vs Handoffs (items 8, 13; Rules agree across agents) - the ticket says "a repeat re-check that logs no line also files no handoff item; a class change files one only where Handoffs says so". But the same ticket makes the Final summary list the PR's latest decline under Needs you on every pass, and Handoffs (manage.md, Mode: drive) says that in a drive pass with `questionBoard` true "everything under Needs you that the board does not already carry is filed as a `kind=handoff` item". A repeat decline is listed under Needs you, so Handoffs files it, contradicting the ticket; and Handoffs' list names no decline, so "only where Handoffs says so" is unresolvable. Scope does not edit Handoffs, so the implementer must guess which text wins. Fix: add to Scope an edit to Handoffs (or a sentence in Auto-merge) stating exactly when a decline becomes a handoff item, for example "a handoff item is filed when a decline line is logged (a new class), and not for a decline line that is only listed again from an earlier log", and have Handoffs' "everything under Needs you" exclude that case. Scenario 2 then holds as written.

## Notes (non-blocking)

- Final summary "merge line or reconcile line" has no fixed format at base (Auto-merge says only "Log each merge"). The `integrated` row always wins, so merges are covered; only the closed-unmerged case rests on a loosely named line. Acceptable since the ticket says that case stays listed.
- A PR blocked by an open stale-body line and also declined will appear as two Needs you items (the stale-body line and the decline). State once that this is intended, or that the decline item is omitted when a stale-body item for the same PR is listed.
- ENG-055 (tested, branch eng-055-...) edits open-PR pass step 3's checks text; expect a textual conflict with this ticket's step 3 edit. Whichever merges second rebases.
- The criterion that the implementer's report quotes base prose is process; keep only if review enforces it.
