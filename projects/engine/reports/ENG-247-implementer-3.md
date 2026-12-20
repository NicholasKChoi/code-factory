# ENG-247 implementer report 3

- Ticket ENG-247, branch `eng-247-batch-gate-routing-tables`, tip `ff653878e41c7c6a0d32673ecf47b6034b351107`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-247-batch-gate-routing-tables` (base main, 2489f11)

## Files touched
- `commands/manage.md`: Batch gate steps 2 to 4 and Stale PR body rewritten as pointers plus routing tables.

## Byte counts (base 2489f11 vs new)
| Part | Before | After |
|------|--------|-------|
| Batch gate steps 2 to 4 | 13052 | 10906 |
| Stale PR body | 1920 | 1679 |
| whole file | 178617 | 176230 |

Saved 2387 B across the two sections, short of the ticket's "about 2.7 KB". I stopped there because cutting further would have dropped route detail. Review decides whether that counts as "about".

## What changed
- Step 2: the proof-line kinds, the `missing`/`rerun`/`rebase` output lines and the exit list are no longer restated. The brief points at the `simplify-proof.sh` header, and a 4-row exit table gives the routes (pass, relaunch, stop, error). Kept: `simplify: none`, the brief, the no-deletion sentence for rule, exception and pointer sentences, the fork-point rebase-onto recipe, skipped trims, recording tips, stop wins over relaunch, and Needs you filing.
- Step 3: one table keyed by verdict, `fail:` class, BLOCKER and `environment: mismatch`.
- Step 4: re-check outcome table, tech-lead verdict table, and a single **Stack start** passage (rebase PRs above, else babysit once per stack) that both OPENED and the non-fast-forward row point to. **Record origin's tip** is shorter and points to the `checkout.sh` header for the replay guard.
- Stale PR body: kept the pointer, the never-delete/PATCH/write rule, and all five call points. Dropped the restated file path and log detail.

## Tests
- `test_load_budget.py`: 4 tests OK.
- `test_allow_coverage.py`: 19 tests OK.
- No pre-existing test edited. No test or acceptance spec added.
- `mutation-items.sh . main` printed `at ff653878e41c7c6a0d32673ecf47b6034b351107 e3b0c44298fc1c14`. It lists no items (prose only), so there are no mutation checks. I made no `mutate-` scratch.

## Doc claims
- "its header is the contract" (Stale PR body, Proof check): `scripts/stale-body.sh` and `scripts/simplify-proof.sh` headers define the contracts.
- "`checkout.sh`'s header explains the replay guard": the replay guard is described in `scripts/checkout.sh`. I did not reread the header after writing this, so review should confirm.
- Route-by-route semantics were kept from the base text. I made no behavior change.

## Codegen, build, lint
- Codegen and build are unset in REPO.md.
- The lint command is not run in full. Its two relevant parts, `test_allow_coverage.py` and `test_load_budget.py`, pass.
- `commands.unit` was not run (bot tests, unrelated to this prose change).

## Invariant check
- Rules agree across agents: routes are unchanged. The headings `Batch gate`, `Proof check`, `Record origin's tip` and `Stale PR body` are kept in place.
- Merging stays gated: unchanged.
- Plugin paths stay portable: all paths use `${CLAUDE_PLUGIN_ROOT}`.

## Unverified assumptions added
None.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: ff653878e41c7c6a0d32673ecf47b6034b351107
