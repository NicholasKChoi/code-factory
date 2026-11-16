# Tech-lead: batch ENG-046-ENG-046

## Decision

PASS. No blockers and no untested hotspots. Opened 1 draft PR.

## PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/94 - base `main` - new - head `80726c9b7049a87a1248101b9bea941f607c5164`

### Merge risk
**low** - message text only: a revert fully undoes it, no exit code or decision in `scripts/checkout.sh` changes, and acceptance tests pin both the added statement and its absence.

### Review focus
No hotspots: the change only adds a clause to one `die 4` message. The condition that picks the clause (`prev` equal to the fetched `origin/<branch>`) is tested both ways: a local rewrite with origin unmoved and the repeat-call case must show it, and the origin-moved, squash-merged, and empty-previous-tip cases must not.

## What I reviewed

- Commit range: `origin/main..80726c9` (3 commits: 63f5345, ddaf367, 80726c9), branch `eng-046-replay-guard-message-when-origin-did-not-move`.
- Files: `scripts/checkout.sh` (+7/-3), `commands/manage.md` (+11/-2), `CHANGELOG.md` (+5/-3), `tests/acceptance/test_checkout.py` (+32/-3). Total +55/-11; +23/-8 without tests.
- Checks:
  - `guard_replay` and `decide_reconcile` are not `criticalPaths` symbols (`read_rows`, `judge_checkout`, `clear_scratch_path`). The change adds a sixth argument and a message clause. Exit codes, the `merge-base` exit-status handling, and the reset/replay decision are unchanged. Under `set -e`, `[[ ... ]] || note=...` is safe.
  - Rules agree across agents: I searched `agents/`, `commands/`, `pipelines/`, `references/`, and `docs/` for statements of the guard's reason. The only ones are in manage.md, at lines 768-775 (step 1), 846-848 (step 2), 869-871 (step 4), and 898-899 (Record origin's tip, still accurate). They match the script.
  - The step 2 claim ("for an update task step 4's re-check of it stops on the replay guard") holds: after a simplify rebase, the lower branch's new commit is local-only, so `ahead > 0`, `prev == origin/<upper>`, and the branch does not descend from `prev`, which gives exit 4.
  - Open question: the ticket's owner question (whether step 4 should treat a simplify-rewritten branch as no move) is left open. The diff only describes current behavior. PROJECT.md Open questions: none.
  - Issue line: the ticket Source is a BACKLOG item and names no GitHub issue, so the body has no issue line. Unverified assumptions: none, so the body has no Preview checks section.

## Non-blocking notes

- Pre-existing, not introduced here: after simplify rebases an upper update task in a stack, step 4's re-check always human-stops that batch (the ticket's open owner question). Expect this stop on every stacked update batch whose lower branch simplify changed until that is decided.
- Pre-existing edge: if simplify's rebase of an upper branch left no local-only commits by cherry (ahead == 0), `decide_reconcile` would choose `reset` and step 4 would see a move instead of a stop. I did not trace a realistic path to this; it is outside this ticket.

## Cleanup

Scratch `tech-lead-ENG-046-ENG-046` removed after writing this report (see the handback for the result).
