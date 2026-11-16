# ENG-050 spec gate 2

Verdict: READY

Base read: origin/main (fetched). Open owner question (Q57, print every pass vs once) has a stated default (every pass). It concerns edge behavior, so it does not block.

All seven gate-1 gaps are closed.

1. `cleanup:` is now described as a new line on stdout. The header Stdout sentence and exit-0 note are in Scope.
2. The check runs on both early returns of `cmd_clean` (`[[ -d $root ... ]] || return 0` and the empty-walk return). Test rows cover each.
3. The fetch form is `git fetch --no-auto-maintenance`. `git help fetch` at 2.43 lists `--[no-]auto-maintenance`.
4. The discovery test observes the `pre-auto-gc` hook. I confirmed at git 2.43 that a plain fetch fires the hook and `--no-auto-maintenance` does not.
5. The agent and command wording is now a doc scan; the discovery.sh part is behavioral.
6. Missing, empty, and locked `gitdir` cases are defined and have test rows.
7. The rule for existing tests is stated.

## Spot checks
- The base has fetches only at `scripts/discovery.sh:18`, `agents/ticket.md:18`, `agents/spec-gate.md:17`, and `commands/manage.md:648`. Other `fetch` hits in `agents/`, `commands/`, `pipelines/`, and `references/` are prose or `checkout.sh fetch`.
- `scripts/migrate-state.sh:45` fetches in a migrated clone, and checkout.sh's own fetches run in factory clones. Both are correctly out of scope.
- `cmd_clean` returns early in the two places Scope names. `read_rows`, `judge_checkout`, and `clear_scratch_path` are untouched, so Risk `standard` is right.
- `manage.md` lines 489-498 are the `clean` output paragraph Scope names. Its sentence "No step ... runs `git worktree prune`" stays true.
- The existing `clean` tests use only live legacy worktrees or none. A grep found no existing test that leaves a stale admin dir and runs `clean`.
- `CleanTest(ScratchBase)` and `legacy_worktree` exist in `tests/acceptance`.
- On Invariants, the only entry in play is "Rules agree across agents". The fetch wording is the complete set found.
- On merge `none` is correct.

## Notes (non-blocking)
- To make the discovery hook fire in a test I had to set `gc.auto=1`, `gc.autoDetach=false`, and `fetch.unpackLimit` high, so fetched objects land loose. Packed objects did not trigger it. The implementer should expect this when building the "without the option it fires" half.
- `CHANGELOG.md` line 151 describes `clean`'s output as `removed` or `kept`. It is history under a released entry and need not change.
