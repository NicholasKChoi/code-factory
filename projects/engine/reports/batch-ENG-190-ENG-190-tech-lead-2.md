# Tech-lead: batch ENG-190-ENG-190

## Decision

No blockers and no untested hotspots, so I opened the draft PR.

- ENG-190: https://github.com/NicholasKChoi/code-factory/pull/276, base `main`, new, head 6a0d6040745db929937c89e29bb6e8c53ebafc5b

### Merge risk
**medium** - changes when the manager's Auto-merge path may merge a PR (a public command surface), but it only adds a check, stays backward-compatible, and a revert undoes it

### Review focus
- [`commands/manage.md:2083-2104`](https://github.com/NicholasKChoi/code-factory/pull/276/files#diff-4840ad7e18ecc310c0c737fea8fad3df576a8d9cc5c95c460fcd74afc64d3264R2083-R2104) - the prose hands the merge decision to `checks-evidence.sh`. If that script ever lets a logged GREEN qualify a head while `requiredChecks` is non-empty, a PR whose required check was skipped still merges - check that this hunk makes the call before any `merge.sh run` and never treats the GREEN line it just logged as evidence - pinned by [`tests/acceptance/test_checks_evidence.py`: test_logged_green_does_not_qualify_a_skipped_required_check](https://github.com/NicholasKChoi/code-factory/pull/276/files#diff-f9aec50053ae97b984410d720f2f193a1626090a091295e576a2c447550ca9eaR196-R207)

## What I reviewed

- Range: 7797143 (merge-base with origin/main) to 6a0d604, one commit.
- Files: `commands/manage.md` (+47/-14), `commands/init.md` (+4/-2), `docs/guide.md` (+1/-1), `tests/acceptance/test_checks_evidence.py` (+13).
- Hand-written LoC: +51/-18, not counting the test.
- Checked against these invariants: Merging stays gated (the change only adds a condition and opens no new merge path), Rules agree across agents (a grep of agents/, pipelines/, references/, and docs/ found no other statement that a babysitter GREEN merges), Plugin paths stay portable (the new call uses `${CLAUDE_PLUGIN_ROOT}`), and State upgrades are never skipped (the REPO.md format is unchanged).
- The new call matches the `checks-evidence.sh` usage header (4 arguments, default bound 300). The test row pins the script's decision: a non-empty list ignores the logged GREEN and exits 1 on a skipped `ci` check, and an empty list shortcuts with no `gh pr checks` call.
- The PR body has an issue line: none, because the ticket's Source is a BACKLOG item.

## Non-blocking notes

- A denied `checks-evidence.sh` call after a babysitter GREEN is handled "as the denied call above". That earlier text says "record no GREEN", but here the GREEN line was already logged before the call. This is harmless: with `requiredChecks` non-empty, `checks-evidence.sh` ignores logged GREENs, and with an empty list that logged GREEN was already sufficient evidence before this change.
- In a drive pass, a babysitter GREEN that follows a failed foreground wait now costs a second wait of up to 300 s. The ticket accepts this.

## Verdict
verdict: OPENED
pr: ENG-190 276 6a0d6040745db929937c89e29bb6e8c53ebafc5b new
