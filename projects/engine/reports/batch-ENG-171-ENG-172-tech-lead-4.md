# Tech-lead gate: batch ENG-171-ENG-172

## Decision

OPENED. No blockers and no untested hotspots. Each task is independent and bases on `main`, so there is no stack. Both branches were pushed (new, plain push) and opened as draft PRs.

## Opened PRs (bottom to top)

### ENG-171: https://github.com/NicholasKChoi/code-factory/pull/238
- base `main`, new, head pushed `cf935dcb6a5d1e9382383cb364e7ba41cd656711`; title set by `pr.sh create`

## Merge risk
**medium** - additive changes to two script contracts that existing callers read (`next.sh`'s new `merge` pick and `then:` line, read by `drive-loop.sh`; `merge.sh decline`'s optional head and line suffix), both backward-compatible and undone by a revert; no `criticalPaths` symbol touched

## Review focus
- [`scripts/declines.py:68-82`](https://github.com/NicholasKChoi/code-factory/pull/238/files#diff-c34ab1480ef2c1909053a983477580eec078f2eb080d72b355831ce88e1b8ee6R68-R82) - if `fires` fires on a final-class decline at the same head (prefix match wrong), every pass picks `merge` forever. If `prints` stays silent at a new head, the PR never converges and its new decline never reaches the owner - check the prefix rule `same_commit` and the FINAL/RETRYABLE split - pinned by [`tests/acceptance/test_next.py`: test_declines_that_cannot_change_on_a_retry_keep_the_base_pick](https://github.com/NicholasKChoi/code-factory/pull/238/files#diff-f6144fdcadada704a05a48129f48f1ea2dbc2b4ee074d423e303fe93f29428e9R563-R599) and [`tests/acceptance/test_merge.py`: test_repeat_rule_compares_heads_for_final_classes_only](https://github.com/NicholasKChoi/code-factory/pull/238/files#diff-cd9e05b14e121aabd1d3382a974508c7a7e3ad27997866cd1cdaa81e427b4a86R214-R235)
- [`scripts/next.sh:307-326`](https://github.com/NicholasKChoi/code-factory/pull/238/files#diff-3bc43e7e8d97e8b0f8dc9e56de5f271eaeec7e6db8036e9bfd643fd6ece354e7R307-R326) - a `merge` pick that comes before an earlier rule, or a `then:` that differs from the rule-off pick, either starves gate work or runs the wrong mode after the retry - check that every pick after the standalone rule goes through `rest` - pinned by [`tests/acceptance/test_next.py`: test_then_is_the_pick_with_the_rule_off](https://github.com/NicholasKChoi/code-factory/pull/238/files#diff-f6144fdcadada704a05a48129f48f1ea2dbc2b4ee074d423e303fe93f29428e9R681-R719)

### ENG-172: https://github.com/NicholasKChoi/code-factory/pull/239
- base `main`, new, head pushed `44b8169848bee5b68a578f001e7d033deab4c632`; title set by `pr.sh create`

## Merge risk
**high** - new concurrency: seven forked collector process groups with kill-before-reap ordering and an interrupt path that must stop every live group and none that were reaped

## Review focus
- [`scripts/retro-gather.sh:359-415`](https://github.com/NicholasKChoi/code-factory/pull/239/files#diff-cedb33d62242ca3e1842397ff94296de4bfeb607ac25d60a825670977984e52fR359-R415) - a kill after a reap can SIGKILL an unrelated process group that reused the pid. A signal that lands between fork and `setpgid`, or outside the blocked window, can leave a collector (and its `gh` or `drive-cost.py` child) running after the script exits - check the signal masking around fork and reap and the `reaped` set on the interrupt path - pinned by [`tests/acceptance/test_retro_gather.py`: test_term_kills_no_reaped_collector](https://github.com/NicholasKChoi/code-factory/pull/239/files#diff-60ef73a13a3d51a2cc92254b93b472678f17d0a5be8f16f1ecd24b7e85315897R547-R601) and [test_term_stops_every_collector_and_writes_no_manifest](https://github.com/NicholasKChoi/code-factory/pull/239/files#diff-60ef73a13a3d51a2cc92254b93b472678f17d0a5be8f16f1ecd24b7e85315897R518-R544)
- [`scripts/retro-gather.sh:115-141`](https://github.com/NicholasKChoi/code-factory/pull/239/files#diff-cedb33d62242ca3e1842397ff94296de4bfeb607ac25d60a825670977984e52fR115-R141) - the window-start reader rejects any `retro` form it does not know (exit 1, no retro). A checkpoint some other writer extends with a new `retro` key stops every retro until the reader learns it - check that the accepted forms match what `record` and `pipelines/milestone.md` (`"retro": {}`) write - pinned by [`tests/acceptance/test_retro_gather.py`: test_rejected_forms_exit_1_naming_the_field](https://github.com/NicholasKChoi/code-factory/pull/239/files#diff-60ef73a13a3d51a2cc92254b93b472678f17d0a5be8f16f1ecd24b7e85315897R402-R421)

## What I reviewed

- Scratch `tech-lead-ENG-171-ENG-172` at `eng-172-retro-gather-script`, with both branches local.
- ENG-171: `origin/main` (0793c9f, the merge-base)...`cf935dc`, 3 commits, 9 files. Reviewable +345/-75 (acceptance tests, +411/-8, excluded): `scripts/declines.py` (new), `scripts/next.sh`, `scripts/merge.sh`, `commands/manage.md`, `docs/guide.md`, `pipelines/retro.md`.
- ENG-172: `origin/main`...`44b8169`, merge-base 285e2d2 (main has moved one commit since, touching only `tests/acceptance/test_question_bot_stale.py`; `git merge-tree` with `origin/main` is clean), 8 commits, 8 files. Reviewable +623/-52 (acceptance tests, +637, excluded): `scripts/retro-gather.sh` (new), `agents/retro.md`, `pipelines/retro.md`, `scripts/allow.sh`, `commands/init.md`, `commands/upgrade.md`, `docs/guide.md`.
- Stack check: each branch's diff against `origin/main` holds only its own task's commits. `git merge-tree` of the two branches is clean: both touch `docs/guide.md` and `pipelines/retro.md`, in separate hunks.
- Invariants checked:
  - Merging stays gated: Mode `merge` reaches merges only through the existing Auto-merge step, with its conditions unchanged.
  - Rules agree across agents: no other reader of the decline line or `next.sh` output in `agents/`, `commands/`, `pipelines/`, `scripts/`, `bot/`. `drive-loop.sh` treats `merge` as a runnable pick. Every launcher of the retro agent passes a bundle dir.
  - State upgrades are never skipped: `checkpoint.json` `retro` keeps `{lastRun, sha}`, and the engine checkpoint's abbreviated `sha` is still accepted.
  - Plugin paths stay portable: only `${CLAUDE_PLUGIN_ROOT}` paths are used.
- Open questions: none in PROJECT.md or either ticket.

## Non-blocking notes

- ENG-172: the base `allow.sh` group now allows `retro-gather.sh *` with no prompt. `gather` creates and writes files in any empty or missing bundle path it is given, and `record` writes `<PROJECT_DIR>/checkpoint.json` for any directory argument. This is a small widening of unprompted writes outside the state dir, comparable to other base-group bookkeeping scripts.
- ENG-171: `next.sh` now exits 1 on an unknown `maxMergeRisk` value while a candidate fires. `drive-loop.sh` turns that into an empty pick and runs the pass anyway, so a typo there costs one session per loop start rather than stopping the loop. This matches the header.
- The two PRs touch the same two prose files. Whichever merges second needs the rebase step, which should be clean.
- PR bodies: the attribution line sits above the `cf-stack` footer so a footer rewrite keeps it. Neither ticket's `Source` names a GitHub issue, so there is no Fixes/Refs line.

## Verdict
verdict: OPENED
pr: ENG-171 238 cf935dcb6a5d1e9382383cb364e7ba41cd656711 new
pr: ENG-172 239 44b8169848bee5b68a578f001e7d033deab4c632 new
