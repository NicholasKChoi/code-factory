# Tech-lead gate: batch ENG-049-ENG-049

## Decision

**NEEDS_SPEC - no PRs opened.** No blockers. One untested hotspot on a `high` merge-risk path. Nothing pushed; branch `eng-049-retro-pick-reconciles-open-prs` stays local at a006e40e699d08d88997c6bf76551573e030d514.

## Untested hotspots

- ENG-049 - `commands/manage.md:771-785` (Open-PR pass step 3, checks bullet) - how it could break: this text is the only thing that decides whether an unattended drive pass treats a PR's CI as green before it runs `gh pr merge --squash --admin`, which skips branch protection (REPO.md `admin: true`, `maxMergeRisk: high`). Suppose the manager trusts the recorded `openPRs.<PR>.headSha`, or matches a GREEN logged at an earlier SHA, or runs no `ci-wait.sh` when `babysit` is false. Then it merges a head whose checks never ran into `main`. Review 1 found exactly this defect in an earlier version of this text. The text is now correct, but it is prose in a command prompt, and no test fails if a later edit, or a manager misreading it, brings the defect back. `tests/acceptance/test_drive_loop.py` covers only the loop script. - test case to add: the spec would move this decision into a small script that the pass calls, so a test can pin it. For example, `scripts/checks-evidence.sh <host/repo> <PR> <recorded-head> <PROJECT_DIR> <babysit true|false>` exits 0 for qualified, 3 for not qualified, and passes `ci-wait.sh`'s exit through otherwise. The cases go in `tests/acceptance/test_checks_evidence.py` on `fixture.py` with `stub_gh`:
  1. Stub `gh pr view` returns headRefOid `B`, recorded head `A`, and `reports/run-1.md` holds `#12 babysit: GREEN at A`, with babysit false. Expect: not qualified, and `gh pr checks` is never called. It catches trusting a stale recorded head or a GREEN logged at an older SHA.
  2. headRefOid `A`, recorded head `A`, run log `#12 babysit: GREEN at A`. Expect: qualified with no `gh pr checks` call. It catches the logged-GREEN path being ignored, which would force a 5-minute wait every pass.
  3. headRefOid `A`, recorded head `A`, the only GREEN is `#12 babysit: GREEN at C`, and babysit true, with stub `gh pr checks` exiting 1. Expect: not qualified, and `gh pr checks` was called. It catches a GREEN at any other SHA counting as evidence.
  4. The same as case 3 with babysit false. Expect: not qualified, with no `gh pr checks` call. It catches the pass watching CI when `babysit` is false.
  5. The GREEN line is for `#13` at `A`. Expect: not evidence for `#12`. It catches matching the SHA without matching the PR.

  If the owner decides a prose-only merge path is acceptable here, a human can waive this hotspot instead. Then the tech-lead opens the PR at merge risk `high` with this entry under Review focus, marked unpinned.

## Merge risk (what the PR would carry)

**high**: security-relevant. It adds a third unattended path into Auto-merge (`gh pr ready`, then `gh pr merge --admin`) for PRs opened in earlier passes. The evidence that qualifies them (checks at the current head, open stops) is read from run logs and GitHub by prose rules. A defect merges unchecked or human-stopped code into `main` past branch protection. Reverting the text undoes the behavior, but it does not undo merges already made under it.

## Blockers

None.

- Invariants:
  - Merging stays gated holds. The pass merges only through Auto-merge, whose conditions, sequence, and denied-permission handling are unchanged (manage.md:1038-1060, where the only hunk is the callers paragraph). It launches no gate or babysitter.
  - Rules agree across agents holds. The GREEN line form at manage.md:1085-1086 matches its reader at :775-777. The intake exception is stated at :173-184 and agrees with the pass at :790-799. `pipelines/retro.md` and `docs/guide.md` agree.
  - State upgrades holds, because no REPO.md field or state format changed.
  - Plugin paths holds.
- Mode `babysit`'s "never watches CI on its own" (manage.md:1072) stays true, because the pass runs `ci-wait.sh` only with `babysit` true.
- No open question was answered. PROJECT.md Open questions is "None yet", and the ticket follows the issue's second proposal.
- No irreversibility in the diff itself, and no secrets or permission changes. There is no new concurrency beyond the same-session babysit race, which step 2 handles; the drive lock keeps out other sessions.

## Reviewed

- Range: `origin/main` (9960960)..a006e40, 4 commits (86f9467, 06cc700, 1d9efc9, a006e40).
- Files: `commands/manage.md` (+84/-14), `CHANGELOG.md` (+11), `pipelines/retro.md` (+4/-1), `docs/guide.md` (+2/-1). In total +101/-16, all prose, with no script or test.
- I read the whole diff and the Auto-merge, Rebases, and Mode `babysit` sections, plus `scripts/ci-wait.sh`, at the tip.
- Gate reports read: ENG-049 review 2 and 3, and the ticket with Re-spec 1-2 and Rework 1-2.

## Non-blocking notes

1. The Auto-merge merge sequence runs `gh pr merge` without `--match-head-commit <sha>`. A push that lands between the checks evidence and the merge is merged unchecked, with `--admin`. This was already true for every caller, and the window is seconds. Adding `--match-head-commit <headRefOid>` would close it for all three callers. This is a backlog candidate.
2. This repeats review note 2. With `autoMerge.maxMergeRisk` empty, step 3 does not say to skip. A manager could run up to 5 minutes of `ci-wait.sh` per candidate before it finds that nothing can merge. Gating step 3 on "`maxMergeRisk` set" would avoid this.
3. This repeats review notes 1 and 3, both of which fail safe. Free-form `not auto-merged` lines from other callers stay open. The GREEN line logs the recorded head rather than the `headRefOid` read after exit 0.
