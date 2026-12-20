# ENG-248 implementer report 5 (Rework 1)

Ticket ENG-248, branch eng-248-manage-load-state-pointers, tip 93f7ef76e1abaabcf8cdc91fe1937bdf2082a9ed,
checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-248-manage-load-state-pointers.
`checkout.sh task` reused the checkout at the prior tip 2795beb; the branch had no `origin/<branch>` ref, so no own-commit check applied.

## Files touched
- commands/manage.md: the two Required fixes plus a 68 B trim.

## Rework fixes done
- [x] manage.md:89 Auto-upgrade step 1 now lists the mode names (`run`, `drive`, `babysit`, `merge`, `milestone <id>` with its id, `debug`, `retro`, `discover`; `next` under `next`). The lock-now and `HELD` rules are kept. Offset trim: the Manager lock `phase`/`NOT HELD` bullet now reads "with no holder, acquire again; with a holder, stop as for `HELD`". It dropped the lease-lapse and takeover explanation, which `scripts/lock.sh` header lines 53-54 and `lapsed_warning` state.
- [x] manage.md:249 Driver handoff now reads "for each item it met off its fast path after it began changing state, and exits 10".

## Section bytes (c04359b -> now)
| Section | Before | After |
|---|---|---|
| Load state | 5079 | 4598 |
| New project | 693 | 655 |
| Manager lock | 2071 | 1596 |
| Files | 7895 | 5657 |
| Driver handoff | 6844 | 5168 |
| Question board | 7183 | 5087 |
| Total | 29765 | 22761 |

The cut is 7004 B, at or above 7,000.

## Tests
- `python3 -m unittest discover -s tests/acceptance -p test_load_budget.py`: 4 run, OK.
- `python3 -m unittest discover -s tests/acceptance -p test_allow_coverage.py`: 19 run, OK.
- No tests added or edited, so there are no mutation items. Prose only; no codegen, build, or lint beyond those two tests.

## Doc claims
The new sentence "with no holder, acquire again; with a holder, stop as for `HELD`" is backed by `scripts/lock.sh` header lines 53-54 and `lapsed_warning`. The mode-name list and "after it began changing state" are the review's exact text.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 93f7ef76e1abaabcf8cdc91fe1937bdf2082a9ed
