# ENG-006 ticket report 2 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-006-rewrite-checkout-statements.md
Base read: origin/main (d0b15a2). Lint: clean (rc 0).

## Summary

ENG-006 "Rewrite every checkout statement in the prompts and docs for clone-based checkouts" (Chore, agents, M1, Risk high, ~150 changed prompt lines across ~20 files, depends on ENG-003, ENG-004, ENG-005). Re-spec 1 fixes the spec-gate gap and folds in the revised design.

- Spec-gate gap fixed: the first criterion no longer demands zero matches of `git worktree (add|remove|prune)`; every match must be a prohibition (common.md never-`git worktree add`, manage.md no-`prune` wording), never a command to run. The allowed list for remaining `worktree` matches now includes the `worktreeRoot` field and paths built from it (common.md and many agents match on it today, which the old list also missed), the legacy `git worktree move`, `clean`'s `legacy worktree` reason, and the init.md / upgrade.md "main checkout or any worktree" sentences (upgrade.md's is at line 9 at base, not 8). Those two sentences are added to Out of scope.
- Design revisions folded in: exit 2 (refused target) is in Unverified assumptions and the agent failure rule, and the path is never deleted by hand. common.md now forbids deleting a checkout or a `.tmp-*` entry by hand (the tmp-name format stays internal; no prompt states it). manage.md logs every `kept (<reason>)` line from `clean` (all six reasons) in the one `cleanup:` line, never as `issue:`. `legacy worktree` is the upgrade handoff and `remove failed` is deferred cleanup. A non-zero `remove` of a leftover scratch leaves the path and gets a note. The state diagram's Scratch to Blocked edge now includes exit 2.
- Changed criteria tagged `(respec 1)`: the grep criterion, the common.md Checkouts criterion, and the manage.md Checkouts criterion. The spec-gate note on `tests/acceptance` is handled by "when it exists".

Diagrams: the existing flowchart (manager, agents, checkout.sh, origin) and the checkout lifecycle state diagram, updated.

Open questions: none.

Overlap: none. ENG-003 to ENG-005 own scripts, migration 005, and templates/REPO.md. Branch names (`<prefix>-<nnn>-<slug>`) pass the scratch-name rule, so `review-<branch>` and `rebase-<bottom branch>` are valid names.
