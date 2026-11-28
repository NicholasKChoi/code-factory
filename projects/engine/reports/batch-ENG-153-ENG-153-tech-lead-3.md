# Tech-lead: batch ENG-153-ENG-153

Decision: OPENED. No blockers and no untested hotspots.

## Opened PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/223, base `main`, new, head 7e896c57d5c9807def6255d9a6d951b0aa8eb49e

### Merge risk
**medium** - it changes a script's CLI behavior and adds `checkpoint.json` writes, but it stays backward-compatible, nothing calls the driver yet, and a revert undoes it.

### Review focus
- [`scripts/run-pass.py:1231-1280`](https://github.com/NicholasKChoi/code-factory/pull/223/files#diff-aff3d7233bfe32e409a6b326423d24136ebc2bc5baf6de6c7315f0b6e98821c6R1231-R1280) - if the PR check is skipped or wrong, the driver records a PR that is not a draft, is closed, or sits at a different head as `in_review`, and the manager's Auto-merge then trusts that `headSha` - check that every `gh pr view` field and the branchTip comparison come before the first write - pinned by [`tests/acceptance/test_run_pass.py`: test_pr_view_mismatch](https://github.com/NicholasKChoi/code-factory/pull/223/files#diff-13d8bec31d13007a927fb086337f8ef5ec886c4f55bd46e93c2b3476e6be3a06R1350-R1363)
- [`scripts/run-pass.py:1306-1327`](https://github.com/NicholasKChoi/code-factory/pull/223/files#diff-aff3d7233bfe32e409a6b326423d24136ebc2bc5baf6de6c7315f0b6e98821c6R1306-R1327) - if the timeout kills only the bash process, a hung `gh pr checks` outlives the pass and keeps polling past the lock lease - check that `start_new_session` and `killpg` cover the whole group - pinned by [`tests/acceptance/test_run_pass.py`: test_ci_timeout_kills_gh](https://github.com/NicholasKChoi/code-factory/pull/223/files#diff-13d8bec31d13007a927fb086337f8ef5ec886c4f55bd46e93c2b3476e6be3a06R1440-R1450)

## What I reviewed

- Commit range: origin/main (e385c63)...7e896c5 (3 commits: 690be2d, ab6b6c8, 7e896c5).
- Files: scripts/run-pass.py (+277/-23), tests/acceptance/test_run_pass.py (+507/-2), CHANGELOG.md (+1).
- Checked against: INVARIANTS.md (Merging stays gated, Rules agree across agents), M4 Safety and contracts, commands/manage.md Batch gate steps 1-4 and Record origin's tip, scripts/verdict.py tech-lead rules, scripts/checkout.sh output lines, scripts/pr.sh create.
- Stack check: one member on origin/main. There was no existing PR. The push was a new branch, and the body was set with `pr.sh body` (rewritten).

## Non-blocking notes

- `scripts/run-pass.py` `_tech_lead_inputs` passes the base as `origin/<baseBranch>` (`... -> origin/main, **new**`). The ticket said `<baseBranch>`, and the manager's own launches write `base main`. A tech-lead that copied it literally into `pr.sh create` would call `gh pr create --base origin/main`, which fails after the push. That is fail-safe (no PR, a handoff), but it wastes a pass. Nothing calls the driver yet, so this has no production impact at merge. Worth aligning to `main` in a follow-up. `test_opened` (tests/acceptance/test_run_pass.py:1144) asserts the current form.
- `on_suite` proceeds when the suite report has no `sha:` key (it only rejects a mismatching one). This holds only if verdict.py requires `sha:` on suite reports. No producer of such a report was cited.
- The lock lease during a CI wait of up to 1 hour stays live: the background renew thread (run-pass.py:1411-1416) keeps renewing it.
- The pre-existing CHANGELOG `## Unreleased` has duplicated `verdict.py` and `question-bot.sh --only` entries from earlier merges. They are not part of this diff.

Scratch removed: see handback.
