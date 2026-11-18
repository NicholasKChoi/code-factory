# Tech-lead: batch ENG-091-ENG-091

## Decision

No blockers, no untested hotspots. Opened one draft PR.

- ENG-091: https://github.com/NicholasKChoi/code-factory/pull/141, base `main`, **new**, head `0ecd603ce80c8d2178302219e1c9c01bba5b35e4`, draft, title `chore: squash and merge commits carry a type badge and a context body`. Body set by PATCH (succeeded).

### Merge risk (verbatim)

**high** - widens always-allowed permissions (`scripts/allow.sh` adds a rule for a script that writes and deletes files under `reports/`) and changes the call sequence around the irreversible `gh pr merge` in Auto-merge.

### Review focus (verbatim)

- [`commands/manage.md:1322-1353`](https://github.com/NicholasKChoi/code-factory/pull/141/files#diff-4840ad7e18ecc310c0c737fea8fad3df576a8d9cc5c95c460fcd74afc64d3264R1322-R1353) - a manager that readies before preparing, merges a `squash` PR without `--subject`/`--body-file`, or skips `clean` on one branch either lands GitHub's default commit or leaves a draft readied with no merge - check each exit branch names its calls in order and that a non-zero prepare exit runs neither `gh pr ready` nor `gh pr merge` - pinned by [`tests/acceptance/test_merge_message.py`: AutoMergeProseTest.test_order_breaks_are_caught, test_each_dropped_phrase_is_missing](https://github.com/NicholasKChoi/code-factory/pull/141/files#diff-c63e34d249dacf3f3593e9c26a3b42fe8367649d75252df8089239b8def52769R389-R406)
- [`scripts/merge-message.sh:173-176`](https://github.com/NicholasKChoi/code-factory/pull/141/files#diff-08a108a985ad5978dcd0e05837f4c8a8c5b86c87ef2bbbc74ae8499fd34b671cR173-R176) - a skip pattern that misses a form lets a ticket id, `#<n>`, or factory path into a commit on the base branch, where history cannot be rewritten - check the skip regex against the id forms tech-lead summaries carry - pinned by [`tests/acceptance/test_merge_message.py`: BodyContentTest.test_no_ids_reach_the_file_or_stdout, test_summary_skips_each_reference_line](https://github.com/NicholasKChoi/code-factory/pull/141/files#diff-c63e34d249dacf3f3593e9c26a3b42fe8367649d75252df8089239b8def52769R119-R222)
- [`scripts/merge-message.sh:57-69`](https://github.com/NicholasKChoi/code-factory/pull/141/files#diff-08a108a985ad5978dcd0e05837f4c8a8c5b86c87ef2bbbc74ae8499fd34b671cR57-R69) - a looser match in `clean` deletes another PR's body file or a stale-body file, which is an open Needs-you item - check the glob plus the anchored name regex - pinned by [`tests/acceptance/test_merge_message.py`: CleanTest.test_clean_removes_only_this_prs_merge_bodies](https://github.com/NicholasKChoi/code-factory/pull/141/files#diff-c63e34d249dacf3f3593e9c26a3b42fe8367649d75252df8089239b8def52769R310-R317)

## Reviewed

- Range `5a61016...0ecd603` (merge-base with origin/main = 5a6101663394310b3f30557ec158daae80eefa4c), 4 commits, all ENG-091 (stack check passed; single member, no base-only branch).
- Files: CHANGELOG.md, agents/tech-lead.md, commands/init.md, commands/manage.md, commands/upgrade.md, scripts/allow.sh, scripts/merge-message.sh, tests/acceptance/test_merge_message.py, tests/acceptance/test_pr_title_prose.py.
- LoC: +774/-25 total; reviewable +303/-25 (acceptance specs, +471, excluded).
- Checked against invariants: Merging stays gated (the script only runs `gh pr view`; ready and merge stay in Auto-merge prose), Rules agree across agents (grep of agents/commands/pipelines/references/docs for merge-failed, Failed merge, gh pr create/merge, stale-body, Decline line: consistent), Plugin paths stay portable, State upgrades (no REPO.md or state format change). Confirmed the graph `pr` cell is a bare number, so the script's row lookup matches production rows. Ran `test_merge_message.py` (20 OK) and `test_pr_title_prose.py` (3 OK) in the scratch.
- Issue line: only ENG-091 names `GitHub issue #86` in tickets/, status `tested`, so `Fixes #86`.

## Non-blocking notes

- Permissions: this repo's `.claude/settings.local.json` holds the `checks-evidence.sh` rule but no `merge-message.sh` rule. After PR 141 merges and the plugin is pulled, every squash auto-merge's preparation call is denied in a headless pass until the owner reruns `bash scripts/allow.sh <code repo>` (plain, no flag). Auto-merge fails safe (stops, Needs you). The manager may want to raise this with the reconcile handoff. The CHANGELOG entry does not tell owners to rerun `allow.sh`, unlike the checks-evidence entry above it.
- Summary lines are the first two physical lines of `## Summary`; a hard-wrapped paragraph yields a sentence cut mid-way, and a dropped middle line splices fragments. Cosmetic only.
- Attribution line placed above the `cf-stack` marker so the rebase agent's footer rewrite keeps it.
