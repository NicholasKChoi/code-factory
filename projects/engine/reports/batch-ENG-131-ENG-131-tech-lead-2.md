# Tech-lead gate: batch ENG-131-ENG-131

## Decision

**OPENED.** No blockers and no untested hotspots. I opened one draft PR.

## PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/194
  - Base: `main`
  - Kind: new
  - Branch: `eng-131-pass-context-check`
  - Pushed head: `64cd9ef79f82baa3a62bffc4066c562e7779ecdd`
  - Title: "feat: Add pass-context.sh and the manager's context-cap checkpoints" (set by `pr.sh`)
  - Draft: yes. Body set: `body #194 rewritten`.
  - Issue line: `Refs #153`. ENG-133 also names GitHub issue #153 and depends on ENG-131, and ENG-133 is live (`draft`), so ENG-131 does not carry `Fixes`.

### Merge risk (copied from the body)

**high** - security-relevant code: it adds two rules to the base permission allow-list that every headless pass runs under (otherwise backward-compatible, a revert undoes it, no `criticalPaths` symbol)

### Review focus (copied from the body)

- [`scripts/allow.sh:61-64`](https://github.com/NicholasKChoi/code-factory/pull/194/files#diff-3bb3a9542c600ed48ac06743f8d667e07a8589f1eac11f8390a0c97cc4933615R61-R64) - a rule broader than one script path would let a headless pass run commands with no approval prompt. The `drive-cost.py` rule is live before that script exists. - check that both rules name one script under the plugin's `scripts/` dir and nothing wider - pinned by [`tests/acceptance/test_pass_context.py`: test_base_group_allows_pass_context_and_drive_cost](https://github.com/NicholasKChoi/code-factory/pull/194/files#diff-b15c6b26804b2b4e033db71ac633bcb95e07bfcadef1f6c63a8d8bc56693cb50R225-R236)
- [`scripts/pass-context.sh:41-54`](https://github.com/NicholasKChoi/code-factory/pull/194/files#diff-740d7fa54dca25238f6d977dc4b242f422ab7e3ef2bae197c20d8cda0610be5aR41-R54) - two failure modes. If the unit check runs after the env read, or the table gains a unit for a point inside a Batch gate, a check could end a pass after a push or merge and before its routing and rebases. That leaves open PRs unrebased and returns unrouted. - check that the unit `case` runs before any env read and that the table holds only the seven safe units - pinned by [`tests/acceptance/test_pass_context.py`: test_a_name_not_in_the_table_exits_2_and_never_reaches_the_cap_check](https://github.com/NicholasKChoi/code-factory/pull/194/files#diff-b15c6b26804b2b4e033db71ac633bcb95e07bfcadef1f6c63a8d8bc56693cb50R77-R100)
- [`scripts/pass-context.sh:59-92`](https://github.com/NicholasKChoi/code-factory/pull/194/files#diff-740d7fa54dca25238f6d977dc4b242f422ab7e3ef2bae197c20d8cda0610be5aR59-R92) - two failure modes. Taking the peak event or counting a sub-agent's usage would end passes early while the real context is small. A strict comparison would let a pass sit exactly at the cap. - check that the last top-level event wins and that the comparison is `>=` - pinned by [`tests/acceptance/test_pass_context.py`: test_only_the_last_top_level_event_counts, test_the_comparison_is_inclusive_at_the_cap](https://github.com/NicholasKChoi/code-factory/pull/194/files#diff-b15c6b26804b2b4e033db71ac633bcb95e07bfcadef1f6c63a8d8bc56693cb50R132-R142)

## Hotspot pins

I read the assertions behind each entry:

- **`AllowRuleTest`:** asserts the exact rule strings in both the printed output and `settings.local.json`.
- **`UsageTest`:** checks rejected names and argument errors under four env setups: env unset, cap 0, a missing stream, and an over-cap stream. Every setup expects exit 2 with no stdout, and the marker must stay unchanged.
- **`StreamTest`:** pins the last-event rule (an earlier top-level event and a later sub-agent event are both over the cap, and the result is still `ok 50000`). It also pins inclusivity at 119999/120000.

I ran `test_pass_context` and `test_allow_coverage` in the scratch checkout: 31 tests, all OK.

## What I reviewed

- **Range:** `b393358..64cd9ef` (merge-base with `origin/main` is `b393358`), 4 commits.
- **Files:** `scripts/pass-context.sh` (new, +93), `scripts/allow.sh` (+5/-3), `commands/manage.md` (+34/-1), `commands/upgrade.md` (+4/-3), `commands/init.md` (+1/-1), `docs/guide.md` (+1/-1), `CHANGELOG.md` (+8).
- **Tests:** `tests/acceptance/test_pass_context.py` (+239), `tests/acceptance/fixture.py` (+2).
- **Size:** +387/-9 in total. The reviewable change, excluding tests, is +146/-9.

## Checks against the flag list

- **Invariants:**
  - Rules agree across agents: the only list of how a drive pass ends is in `manage.md`, and it now has Context cap. Every list of the base allow group (`allow.sh` header, `upgrade.md` both lists, `init.md`) names both scripts. The `docs/guide.md` LOOP row is updated.
  - Merging stays gated: no PR create, ready, or merge step.
  - Plugin paths stay portable: every call uses `${CLAUDE_PLUGIN_ROOT}`.
  - State upgrades: no REPO.md field or state format change.
- **Irreversibility:** none.
- **Concurrency:** none new. The script reads a file the pass writes, and a cut line is skipped.
- **Open questions:** PROJECT.md has none open. The ticket has none.
- **Milestone safety:** the M3 rule that a pass ending at the cap ends cleanly holds. The exit-3 path ends through the Final summary order with rows unchanged.
- **Blast radius:** inert until `drive-loop.sh` exports the two variables (ENG-133). Every check prints `off` until then.

## Non-blocking notes

- The `Bash(python3 $scripts/drive-cost.py *)` allow rule is installed before `scripts/drive-cost.py` exists (ENG-134). The path is inside the owner's plugin checkout, so it adds no effective exposure beyond the other base rules. The ticket and design call for it.
- Checkpoint placement in `manage.md` is prose. Tests cover only that each written call is one the script accepts (`PromptCallTest`), not where the manager runs it. No pass can hit the cap until ENG-133, so I did not list it as a hotspot.
- `commands/upgrade.md` lines 31 and 39 grew past the file's usual wrap width. This is cosmetic only.
- I rated the PR `high` because of the allow-list factor. Without that factor it would be `medium`: it adds a new CLI script and changes a manager prompt, both backward-compatible and undone by a revert.

## For the manager

- Record ENG-131: PR #194, head `64cd9ef79f82baa3a62bffc4066c562e7779ecdd`, Merge risk high.
- The scratch checkout `tech-lead-ENG-131-ENG-131` is removed after this report is written.
