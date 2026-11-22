# ENG-134 spec-gate report 2

Verdict: READY

ticket-lint at origin/main: no errors, no warnings.

## Gaps

none

## Checks run
- Grounded scope: `agents/retro.md` (5 Gather steps today, so step 6 is new; Write section Metrics list present), `commands/upgrade.md` costs sentence, `docs/guide.md` RETRO row (`pr-comments.sh` only), `tests/acceptance/test_lock.py` and `test_allow_coverage.py` all exist at origin/main. The new files are marked new.
- Dependency: ENG-131 is integrated. `scripts/allow.sh` has `Bash(python3 $scripts/drive-cost.py *)` and `upgrade.md` lists `drive-cost.py` in the lookup and no-flag lists. The base rule therefore matches the unprefixed retro call.
- Log line forms match `scripts/drive-loop.sh` `summarize` (`session=<id> cost=<c>`, `-` for no cost, `session=None`). Real drive logs show the `pass <n>: ok ... session= cost=` shape.
- Attribution rules, window, exits, output and the retro Previous-column text match design/M3.md C5 and C7. The ticket's additions (message.id dedup, zero-W to manager, `session=None`, no idPrefix, script-failure behavior) come from design questions 11-14 as adopted in the plan.
- Criteria are observable fixture tests, with no search-over-code criteria and no stale pinned counts. The only fixed values are inputs and design constants, and the $276 baseline is "about", recorded and not asserted.
- Existing tests: only `test_allow_coverage.py` depends on the change, and Scope covers it.
- Risk `standard` is right: no criticalPaths symbol changes, and the script adds no merge or PR step.
- No rule exceptions are added. On merge `none` is valid.
- The invariant cross-file agreement was checked: `pipelines/retro.md` says only "present the metrics", with no list to update.

## Notes (non-blocking)
- The Overlap section calls ENG-131 `draft`, but TASK-GRAPH shows it `integrated`. Scope item 3 ("ENG-131 adds the script to the lookup lists") is already true at main. The implementer reads the current `upgrade.md`, which already carries the `pass-context.sh` clause at the end of the costs sentence. Extend that sentence.
- The Gather step 6 call is for this project only, while the retro's other Gather steps span all projects. The ticket states this, so no change is needed.
