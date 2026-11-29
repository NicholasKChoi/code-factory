# Tech-lead: batch ENG-178-ENG-188

## Decision

No blockers and no untested hotspots. I pushed both branches and opened them as two independent draft PRs, each based on `main`.

- https://github.com/NicholasKChoi/code-factory/pull/265 - base `main` - new - head 96c171088ac30ecc60a1a0fa6e1d9971a0e52c23 - mergeable: MERGEABLE

  ## Merge risk
  **high** - new cross-process ordering between the bot's request take and the loop's request write (lock release before write, rename-take, no-clobber lean create)

  ## Review focus
  - [`bot/run.py:204-230`](https://github.com/NicholasKChoi/code-factory/pull/265/files#diff-e116a9529b3c2ba96294bdd8198e505ef23fbe6e156a2f595429e685366b727cR204-R230) - a sweep that started a drive while an interactive manager holds or awaits the lock would spend the request on a start that exits at the lock, losing the answer's drive; a take that deletes by name could drop a full request that lands mid-take - check the wait comes before the rename and the rename precedes the read - pinned by [`bot/tests/test_discord.py`: test_a_request_waits_while_an_interactive_manager_holds_or_waits_for_the_lock](https://github.com/NicholasKChoi/code-factory/pull/265/files#diff-dbec36c51eca7d919b73818481b5839976edbe3a5bc14624ce79be6ab286980dR856-R905) and [test_a_full_request_landing_during_the_take_of_a_lean_one_is_kept](https://github.com/NicholasKChoi/code-factory/pull/265/files#diff-dbec36c51eca7d919b73818481b5839976edbe3a5bc14624ce79be6ab286980dR761-R790)
  - [`scripts/drive-loop.sh:676-690`](https://github.com/NicholasKChoi/code-factory/pull/265/files#diff-74e2e74b61842c325f69552f9d030669504fffbd94f9269ad89c1950658d3229R676-R690) - writing the request before both locks are released lets a sweep spend it on a start that finds the flock held and only touches `.rerun`, which the yielded loop never checks - check release, trap clear, and fd close precede `leave_request` - pinned by [`tests/acceptance/test_drive_loop.py`: test_a_yield_stop_leaves_a_request_after_releasing_its_locks](https://github.com/NicholasKChoi/code-factory/pull/265/files#diff-b6f350ce2ffc0a3cca972871ad37207c689321b22d372728b7bd29d59f000d2aR606-R623)
  - [`scripts/drive-loop.sh:140-156`](https://github.com/NicholasKChoi/code-factory/pull/265/files#diff-74e2e74b61842c325f69552f9d030669504fffbd94f9269ad89c1950658d3229R140-R156) - a lean write that replaced an existing full request would resume an owner's answer as a lean drive, skipping standard and high work - check the lean branch only hard-links and treats a taken path as success - pinned by [`tests/acceptance/test_drive_loop.py`: test_a_full_request_is_never_downgraded](https://github.com/NicholasKChoi/code-factory/pull/265/files#diff-b6f350ce2ffc0a3cca972871ad37207c689321b22d372728b7bd29d59f000d2aR676-R702)

- https://github.com/NicholasKChoi/code-factory/pull/266 - base `main` - new - head b00bdeac81f82485321c44afb5b3567bee917d2c - mergeable: CONFLICTING (see notes)

  ## Merge risk
  **low** - docs only; a revert fully undoes it and it touches no public surface or `criticalPaths` symbol

  ## Review focus
  No hotspots: prose-only change to `docs/guide.md`, with no executable behavior

## Reviewed

- ENG-178: `a15e37b..96c17108` (4 commits) against merge-base a15e37b. Files: `bot/run.py` (+82/-14), `scripts/drive-loop.sh` (+42/-6), `docs/guide.md` (+14/-5), `bot/tests/test_discord.py` (+167), `tests/acceptance/test_drive_loop.py` (+243). That is +138/-25 of reviewable change.
- ENG-188: `a15e37b..b00bdeac` (1 commit). `docs/guide.md` only (+6/-3).
- Invariants checked:
  - No owner answer is lost: the request now waits instead of being spent.
  - Merging stays gated: no new `gh pr` step.
  - Rules agree across agents: no prompt states the old dropped-answer behavior.
  - Plugin paths stay portable: no command or agent was edited.
  - No `criticalPaths` symbol is touched; `lock.sh` is unchanged.
- Each Review focus entry has a test whose assertions fail when that logic breaks. I read the assertions in the diff.
- PROJECT.md Open questions: none.
- Stack check: both are standalone branches off a15e37b. Each diff contains only its own task, and there is no stacking.

## Non-blocking notes

- **ENG-188 is superseded by base.** `origin/main` 87de979 ("Route the driver handoff in the manager and document the driver") rewrote all three passages ENG-188 edits, with a fuller pass-driver description and a new paragraph. That is why PR #266 conflicts on `docs/guide.md`. Resolving the conflict in favor of main would leave the PR empty. I recommend discarding ENG-188 and closing #266 rather than rebasing it. I opened it only as instructed.
- **ENG-178 merges cleanly** onto current `main` (87de979). Main's changes since the fork do not touch `bot/run.py` or `scripts/drive-loop.sh`. ENG-178 and ENG-188 also merge cleanly with each other.
- **New `lean=yes` key in the drive request file.** It is additive. A bot without this change ignores it and starts a full drive, and the design names it as an additive key. The "State upgrades" invariant's paths do not cover `scripts/drive-loop.sh`, and I found no migration need.
- **Possible orphan `<request>.<pid>.taken` file.** The bot can leave one if it dies between the rename and the remove. It is harmless; nothing reads it.
- **Stale `.rerun` marker.** A yield stop leaves any `.rerun` marker in place. The resumed loop clears it at its first pass, so it is harmless.

## Verdict
verdict: OPENED
pr: ENG-178 265 96c171088ac30ecc60a1a0fa6e1d9971a0e52c23 new
pr: ENG-188 266 b00bdeac81f82485321c44afb5b3567bee917d2c new
