# Tech-lead gate: batch ENG-160 to ENG-173 (standalone)

## Decision

No blockers and no untested hotspots. I pushed all three branches and opened a draft PR for each against `main`. I did not rebase them: each branch's merge base is still the old main 0793c9f.

## PRs (bottom to top)

### ENG-160: https://github.com/NicholasKChoi/code-factory/pull/243
- base: main, new, head 64e6712e6967264fab781d6429daabe66479899e

## Merge risk
**low** - test-only change; a revert fully undoes it and no public surface or critical path is touched.

## Review focus
No hotspots: a test-harness change with no production code; its failure mode is a flaky or vacuous test, not a production defect.

### ENG-167: https://github.com/NicholasKChoi/code-factory/pull/244
- base: main, new, head d5d9078dbecb1a56f77c7f930ebc6fe7404a5a5f

## Merge risk
**medium** - changes the manager's babysitting and Rebases control flow and adds an `allow.sh` permission rule (public surface), but it is backward-compatible and a revert undoes it.

## Review focus
- [`scripts/babysit-start.sh:140-152`](https://github.com/NicholasKChoi/code-factory/pull/244/files#diff-f8874d78764cbec5f20dc2c38c1b59c029ba5eb9e0b0d22fc0f78ac67258932eR140-R152) - a head check that passed a stale or absent recorded head would start a walk whose GREEN Auto-merge then refuses or merges against the wrong pin - check that every entry, not only the first, is compared and that an absent `headSha` counts as a mismatch - pinned by [`tests/acceptance/test_babysit_start.py`: HeadCheckTest.test_every_entry_is_checked](https://github.com/NicholasKChoi/code-factory/pull/244/files#diff-3f06e35f6701edbc538f6156228f1a849fe54610989ffcb1c95cb6a1ceffca3eR81-R98)
- [`scripts/babysit-start.sh:94-101`](https://github.com/NicholasKChoi/code-factory/pull/244/files#diff-f8874d78764cbec5f20dc2c38c1b59c029ba5eb9e0b0d22fc0f78ac67258932eR94-R101) - a wrong skip would leave rebased PRs unwatched (never auto-merged) or start a second walk over one already in flight - check that `babysit: false` skips `update-push` and `direct` but not `fixed`, and that `--in-flight` skips before the graph is read - pinned by [`tests/acceptance/test_babysit_start.py`: SkipTest](https://github.com/NicholasKChoi/code-factory/pull/244/files#diff-3f06e35f6701edbc538f6156228f1a849fe54610989ffcb1c95cb6a1ceffca3eR101-R142)

### ENG-173: https://github.com/NicholasKChoi/code-factory/pull/245
- base: main, new, head 818db06b9b8ac09d4759d7e898d8a919c6e0ff75

## Merge risk
**low** - documentation only; a revert fully undoes it and no public surface or critical path is touched.

## Review focus
No hotspots: a documentation change with no executable code.

## Reviewed

- ENG-160: 0793c9f...64e6712 (2 commits), `tests/acceptance/test_run_pass.py`, +21/-7.
- ENG-167: 0793c9f...d5d9078 (2 commits), 8 files: `commands/{init,manage,upgrade}.md`, `docs/guide.md`, `scripts/{allow,babysit-start,pass-context}.sh`, `tests/acceptance/test_babysit_start.py`. +457/-21 in all; +245/-21 without the test.
- ENG-173: 0793c9f...818db06 (1 commit), `CLAUDE.md`, +8/-0.
- Checked against these invariants:
  - Merging stays gated: the script only prints a decision, and merges still go through Auto-merge under the Head pin.
  - Rules agree across agents: the Rebases caller list, Batch gate step 4, the Mode `babysit` FIXED restart, the `pass-context.sh` header, and the init and upgrade allow lists agree. `agents/babysitter.md` holds no conflicting restart rule.
  - State upgrades: no `REPO.md` field or state format changes.
- I checked the assumptions `babysit-start.sh` makes about live state: the graph's `pr` cells are bare numbers and the `openPRs` keys are PR-number strings. Both hold in the engine project.
- The PR ticket Sources name no GitHub issue, so no PR has a Fixes or Refs line. Every ticket says `Unverified assumptions: none`, so no PR has a Preview checks section.

## Non-blocking notes

- `scripts/babysit-start.sh` is committed as mode 100644. Every caller and the allow rule run it as `bash <path>`, so this is harmless, though it differs from the sibling scripts, which are 100755.
- ENG-167's ticket Rework notes mention CHANGELOG, which `main` has since removed. The diff does not touch it, so nothing is affected.

## Verdict
verdict: OPENED
pr: ENG-160 243 64e6712e6967264fab781d6429daabe66479899e new
pr: ENG-167 244 d5d9078dbecb1a56f77c7f930ebc6fe7404a5a5f new
pr: ENG-173 245 818db06b9b8ac09d4759d7e898d8a919c6e0ff75 new
