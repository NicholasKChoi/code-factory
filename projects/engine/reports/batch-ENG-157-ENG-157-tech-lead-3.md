# Tech-lead report: batch ENG-157-ENG-157 (tech-lead-3)

## Decision

No blockers, no untested hotspots. Stacked draft opened.

## Opened and updated PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/214 - base `main` - **new** - head pushed `cdc1fa8d58637356c6684d1d270cfe79facb57d1`
  - Title (set by pr.sh): `fix: Let drive passes reach the model API from a sandboxed session`
  - Draft: yes. Body set (`body #214 rewritten`).
  - **GitHub merge state: `DIRTY` / `mergeable: CONFLICTING`** (checked twice after the body write). origin/main (f5da09a) added a `CHANGELOG.md` `## Unreleased` entry at the same spot as this branch's entry (both insert right after the `## Unreleased` heading). Local `git merge-tree` (git 2.43) reports a clean merge, but GitHub decides: the PR needs a rebase onto main (rebase.sh / rebase agent) before it can merge. No other file overlaps (origin/main's other changes are `scripts/drive-cost.py`, its test, and one line of `docs/guide.md` in a different section).

### Merge risk
**high** - security-relevant: the flag widens the sandbox network allowlist for every sandboxed command (GitHub and Datadog intake are possible egress routes); it is opt-in and a revert of the script does not remove hosts already written to a user's settings.

### Review focus
- [`scripts/allow.sh:109-127`](https://github.com/NicholasKChoi/code-factory/pull/214/files#diff-3bb3a9542c600ed48ac06743f8d667e07a8589f1eac11f8390a0c97cc4933615R109-R127) - with `--user` this rewrites `~/.claude/settings.json`; a merge that replaced instead of extended `allowedDomains`, or wrote past a wrong-typed `sandbox` value, would silently drop the owner's own sandbox settings in every repo - check the type walk stops at the first missing key and exits before the permission merge, and that existing entries survive - pinned by [`tests/acceptance/test_allow.py`: test_merge_keeps_existing_entries_and_a_rerun_adds_nothing, test_wrong_typed_sandbox_value_exits_and_leaves_the_file_alone](https://github.com/NicholasKChoi/code-factory/pull/214/files#diff-02b997c7efb747372f317883a6426e10769f983b844b6210bbefb9c9b4bab491R56-R98)
- [`scripts/drive-loop.sh:268-269`](https://github.com/NicholasKChoi/code-factory/pull/214/files#diff-74e2e74b61842c325f69552f9d030669504fffbd94f9269ad89c1950658d3229R268-R269) and [`491-496`](https://github.com/NicholasKChoi/code-factory/pull/214/files#diff-74e2e74b61842c325f69552f9d030669504fffbd94f9269ad89c1950658d3229R491-R496) - detection wider than the final result text would stop a drive without its retry whenever a pass merely quoted the error (factory tickets and the issue do) - check only the last result event's `result` string is read, and only on a failed pass - pinned by [`tests/acceptance/test_drive_loop.py`: ProxyRefusedTest.test_proxy_refused_pass](https://github.com/NicholasKChoi/code-factory/pull/214/files#diff-b6f350ce2ffc0a3cca972871ad37207c689321b22d372728b7bd29d59f000d2aR589-R628)

## What I reviewed

- Range: `169e3fd...cdc1fa8` (one commit, `fix: Let drive passes reach the model API from a sandboxed session`); bottom base = merge-base with origin/main (169e3fd).
- Files: `scripts/allow.sh` (+44/-4), `scripts/drive-loop.sh` (+16/-4), `commands/init.md` (+15/-4), `commands/manage.md` (+3/-1), `docs/guide.md` (+9), `CHANGELOG.md` (+1), `tests/acceptance/test_allow.py` (+117, new), `tests/acceptance/test_drive_loop.py` (+57/-1). Reviewable +88/-13 excluding tests.
- Stack check: single member on `main`, diff holds only this task's commit.
- Hotspot pins: read the assertions of the three tests cited above. test_allow merge test asserts every pre-existing key and entry survives and the array order is existing + new; the wrong-type test asserts non-zero exit, key name in stderr, byte-identical file, no `.tmp`, across null and string for all three keys. ProxyRefusedTest tables proxy text in the final result (stop after one session, stop line names `allow.sh --with-network`, `rerun` exists) against the string in raw/tool/assistant lines, an earlier result event, after the result, no result event, and an ok pass (each retried or continuing).
- Issue line: only ENG-157 names `GitHub issue #209` in the project's tickets, so `Fixes #209`.

## Flags checked

- Invariants: Rules agree across agents - the failed-pass rule is restated in `commands/manage.md` and the drive-loop header consistently; the allow.sh command form appears in init.md (updated) and upgrade.md (intentionally unchanged: the flag adds no permission rule, per ticket Scope). No other statement of the retry rule in agents/commands/pipelines/references. Merging stays gated: no gh pr create/ready/merge added. Plugin paths: init.md uses `${CLAUDE_PLUGIN_ROOT}`. State upgrades: no REPO.md/state change.
- Security: widened sandbox egress is opt-in, documented with its egress cost in init.md and guide.md, and the host set is the owner's answer (Q155 option C), not a unilateral choice. Rated high, not a blocker.
- Contracts: the drive log stop line keeps the `stopped: pass failed (<result>)` prefix; no reader of `stopped:` lines outside drive-loop.sh found in bot/, scripts/, commands/, agents/, pipelines/. `summarize` is used only inside drive-loop.sh. The `added N rule(s)` line form is unchanged; allow.sh's python argv is unchanged.
- Irreversibility: none in the code; hosts written to a settings file persist after a revert (noted in Merge risk).

## Non-blocking notes

- The PR is CONFLICTING on GitHub (CHANGELOG.md `## Unreleased` head); it needs a rebase before merge. The task's own commits are unaffected; the conflict is the adjacent CHANGELOG entry only.
- The proxy-refused stop line uses `$repo` and suggests the repo-level form; an owner who wants `--user` must add it themselves. Docs name `--user`, so this is fine.
- Unverified assumptions (Claude Code reads `sandbox.network.allowedDomains` from these files for `claude -p` children; the real CLI ends a refused pass with a result event whose text holds `ERR_PROXY_TUNNEL`) are carried as Preview checks in the PR body.

## Cleanup

Scratch `tech-lead-ENG-157-ENG-157` removed after this report (see handback for the result).
