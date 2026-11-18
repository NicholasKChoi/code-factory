# Tech-lead gate: batch ENG-088-ENG-088

## Decision

APPROVE - one draft PR opened. No blockers, no untested hotspots.

## PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/140 - base `main` - new - head `05d2120ac55b61fd9ba9e63bd401cda55fff1367` (branch `eng-088-simplify-must-run-skill`)

### Merge risk
**medium** - touches a public surface (a new always-allowed permission rule in `allow.sh`, a new script CLI, and the Batch gate control flow in `commands/manage.md`); backward-compatible, no state format change, and a revert undoes it.

### Review focus
- [`scripts/simplify-proof.sh:81-94`](https://github.com/NicholasKChoi/code-factory/pull/140/files#diff-bf8f99c3eb612b3d7219c8eb63e191b7dd74b9ec4e131dc367be2f47a2694f33R81-R94) - a wrong range start or a dropped once-only bound would either leave upper members off the new tip after a relaunch or loop relaunches - check the range starts at the lowest missing trimmed member and a relaunch run never returns relaunch - pinned by [`tests/acceptance/test_simplify_proof.py`: test_range_starts_at_lowest_missing_trimmed_member_and_runs_to_the_top, test_missing_proof_on_relaunch_is_stop](https://github.com/NicholasKChoi/code-factory/pull/140/files#diff-f522f1bcf20de54f42e523e964349912717578e01c642b603d7dc0aa674cc166R47-R73)
- [`scripts/simplify-proof.sh:70-79`](https://github.com/NicholasKChoi/code-factory/pull/140/files#diff-bf8f99c3eb612b3d7219c8eb63e191b7dd74b9ec4e131dc367be2f47a2694f33R70-R79) - a SHA from another branch accepted as proof lets an unsimplified member reach suite and PR - check the ancestry test runs in the member's checkout against the member's branch - pinned by [`tests/acceptance/test_simplify_proof.py`: test_sha_on_another_branch_counts_as_missing](https://github.com/NicholasKChoi/code-factory/pull/140/files#diff-f522f1bcf20de54f42e523e964349912717578e01c642b603d7dc0aa674cc166R53-R56)

Body also carries `Fixes #67` (ENG-088 is the only ticket naming GitHub issue #67), one Preview check from the ticket's Unverified assumptions, and the `cf-stack` footer (single PR).

## Reviewed

- Range: `aa5e663f3da15734ac36c22cbf09572279a7b463...05d2120` (3 commits: 9fa1566, f79fba5, 05d2120).
- Files: CHANGELOG.md, commands/init.md, commands/manage.md, commands/upgrade.md, scripts/allow.sh, scripts/simplify-proof.sh (new), tests/acceptance/test_manage_next_calls.py, tests/acceptance/test_simplify_proof.py (new).
- LoC: +327/-10 total; +142/-10 excluding acceptance tests.
- Ran in scratch: `test_simplify_proof`, `test_manage_next_calls`, `test_allow_coverage` - 33 tests OK.
- Invariants checked: Rules agree across agents (grep of agents/, commands/, pipelines/, references/, README.md, docs/guide.md for simplify statements found no contradiction; Gate order row and Recorded PR head note still hold); Merging stays gated (script runs only `git merge-base --is-ancestor`, no `gh`, no push); Plugin paths stay portable (`${CLAUDE_PLUGIN_ROOT}` used); State upgrades (no REPO.md field or state format change, no migration needed). No open questions in PROJECT.md.
- Stack check: single member on `origin/main` merge-base; no existing PR for the branch before creation.

## Non-blocking notes

- Widened permissions: `scripts/allow.sh:54` adds `Bash(bash $scripts/simplify-proof.sh *)` to the no-flag group. The script is read-only, validates the SHA as 7-40 hex before passing it to git, and passes arguments as an argv list (no shell), so the rule is no broader than its siblings (`next.sh`, `discovery.sh`). Not a blocker.
- A missing or unreadable first-run report maps to exit 2 (stop), while the manage.md Rules entry reruns an agent once when its report is missing. They compose (the Rules rerun happens on agent return, before the proof check), but the order is implicit in prose.
- Known limits accepted by the ticket: `skill` and `no-change` proofs are presence-only, and a `commit` proof naming an older ancestor (an implementer commit) passes. Already filed to BACKLOG.md per the simplify report.
- Body helper file left at `/home/choin/git/code-factory/.claude/code-factory/projects/engine/reports/pr-140-body.md` (input to the `gh api` PATCH), removed after this report unless removal fails.
