# ENG-249 implementer report 11 (Rework 3, text-only)

- Ticket: ENG-249. Branch: eng-249-manage-drive-next-checkouts-pointers. Tip: 05c702bec38085f6f34de55ceee0e3d67cc615ad (parent 2ffa407). Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-249-manage-drive-next-checkouts-pointers
- `checkout.sh task` reused the checkout; tip unchanged (2ffa407), no `origin/<branch>` ref, so no own-commit check applies.

## Files touched
- commands/manage.md (Checkouts section only): three edits per the Rework 3 checklist.
- tickets/ENG-249-...md: Rework 3 boxes ticked.

## Rework 3 items done
- Line 914: restored "No step removes `.claude/worktrees` entries or runs `git worktree prune`." after "`legacy worktree` is the legacy handoff below." Listed as kept.
- Line 901: now "Exit 1 is deferred cleanup and exit 5 is the legacy handoff below." Cut "the header of `checkout.sh` states every exit": stated twice in manage.md; Checkouts' first paragraph holds it.
- Line 872: now "`checkout.sh`'s header is the contract for each subcommand." Cut the subcommand list: stated twice in manage.md; Checkouts' first paragraph holds it.

## Bytes
- Base 2489f11: 178,617 B. Before this pass (2ffa407): 170,616 B. After: 170,596 B (limit 170,617 B; 8,021 B under base).

## Tests
- test_load_budget.py: 4 tests OK. test_allow_coverage.py: 19 tests OK. No test files changed; no Bug, so no regression run. No unit tests or mutation items added (prose only; `mutation-items.sh` lists nothing for this diff).
- Doc claims: the three sentences above; the header of `scripts/checkout.sh` holds each subcommand's contract and exits. The no-prune sentence is the base wording.
- Codegen/build/lint: none set for a prose-only change; not run.
- Invariants: no script, agent, pipeline, reference, bot, or test diff (diff is commands/manage.md only, 3 insertions, 5 deletions).
- Unverified assumptions added: none. Defects/out-of-scope findings: none.

## Verdict
verdict: needs_review
tip: 05c702bec38085f6f34de55ceee0e3d67cc615ad
