# Tech-lead gate: batch ENG-004 (M1)

## Decision

PASS - no blockers and no untested hotspots. Opened one draft PR.

## Opened PRs (bottom to top)

- ENG-004: https://github.com/NicholasKChoi/code-factory/pull/36 - base `main`, head `eng-004-checkout-sh-scratch-and-clean` at d2a294f23d88c40b160e74ec5e116c5ca5ececf0, draft.

### Merge risk (verbatim)

**high** - security-relevant: `checkout.sh` is on the always-allowed list, and `clean` is a bulk `rm -rf` over every checkout under `<root>`, judged by graph rows across all projects. A misjudged row deletes a live task's work tree with no prompt. The script is otherwise unused, and a revert undoes it.

### Review focus (verbatim)

- [`scripts/checkout.sh:576-602`](https://github.com/NicholasKChoi/code-factory/pull/36/files#diff-9a1f27ce003993721c6eeb3f2cdbe635c853ad9a92edba83ffc896f949f164fbR576-R602) - how this could break: if one graph is skipped, or an empty `branch` cell shifts `status` into the branch field, a branch that is live in that graph reads as retired or unknown, and its checkout is deleted. What to check: the `graph.sh` failure path calls `die 1` before step 2; the tab split keeps empty fields; `ARCHIVE.md` rows only ever add to `retired`. Pinned by [`tests/acceptance/test_checkout.py`: test_unreadable_graph_exits_1_before_removing_anything](https://github.com/NicholasKChoi/code-factory/pull/36/files#diff-6173be227183c758ee387210a8651b2b8d9cd819b81c9d257fa048a88316099aR1438-R1453) and [test_task_checkouts_are_judged_by_path_and_graph_rows](https://github.com/NicholasKChoi/code-factory/pull/36/files#diff-6173be227183c758ee387210a8651b2b8d9cd819b81c9d257fa048a88316099aR1374-R1389).
- [`scripts/checkout.sh:612-627`](https://github.com/NicholasKChoi/code-factory/pull/36/files#diff-9a1f27ce003993721c6eeb3f2cdbe635c853ad9a92edba83ffc896f949f164fbR612-R627) - how this could break: if the order of the `live` and `retired` tests flips, a branch that is retired in one project but live in another is removed while that project still works on it. What to check: `debug/` comes first, then `live`, then `retired`; an unknown branch is kept; untagged clones fall to `no checkout tag` and are never removed; a scratch checkout is removed only when its project tag equals the slug. Pinned by [`tests/acceptance/test_checkout.py`: test_branch_on_retired_or_archived_rows_is_removed_and_another_projects_live_row_keeps_it](https://github.com/NicholasKChoi/code-factory/pull/36/files#diff-6173be227183c758ee387210a8651b2b8d9cd819b81c9d257fa048a88316099aR1420-R1436) and [test_clean_removes_this_projects_scratch_and_leaves_another_projects_silently](https://github.com/NicholasKChoi/code-factory/pull/36/files#diff-6173be227183c758ee387210a8651b2b8d9cd819b81c9d257fa048a88316099aR1351-R1359).
- [`scripts/checkout.sh:515-532`](https://github.com/NicholasKChoi/code-factory/pull/36/files#diff-9a1f27ce003993721c6eeb3f2cdbe635c853ad9a92edba83ffc896f949f164fbR515-R532) - how this could break: `scratch <name>` runs `rm -rf <root>/<name>` before cloning. If a kind falls through to `remove_path`, a task checkout, another project's scratch, or a dir holding checkouts (for example `debug`) is deleted. What to check: every kind except `absent`, own-project `scratch`, and a `plain` dir holding no checkout exits before `remove_path`. Pinned by [`tests/acceptance/test_checkout.py`: test_existing_path_scratch_does_not_own_is_refused_untouched](https://github.com/NicholasKChoi/code-factory/pull/36/files#diff-6173be227183c758ee387210a8651b2b8d9cd819b81c9d257fa048a88316099aR1220-R1266).

## What I reviewed

- Commit range: `642058476aa1` (origin/main, the merge base)..`d2a294f` (2 commits: e2f8056 script and changelog, d2a294f acceptance cases).
- Files: `scripts/checkout.sh` (+183/-18), `CHANGELOG.md` (+6), `tests/acceptance/test_checkout.py` (+511/-25). Reviewable: +189/-18.
- I read the full script at the branch tip (helpers `kind_of`, `walk_checkouts`, `cleanup_parents`, `make_tmp`, `move_into_place`, `clone_into_tmp`, `branch_source`, `check_source_not_legacy`, the EXIT and ERR traps), the CleanTest and ScratchTest assertions, INVARIANTS.md, the M1 Safety and contracts section, the design's `clean` table (including its concurrency row), and the ticket.
- I ran `graph.sh list branch status` on the live TASK-GRAPH. Output is id, branch, status separated by tabs; an empty branch prints as an empty field (ENG-006 row), which matches the parse in `read_rows`.
- Invariants: Merging stays gated holds (no `gh`, no push in the script). Rules agree across agents holds (the header matches the design's closed reason list, and no prompt changed). No state format change, so no migration is needed.
- Stack check: a single branch on `main`; its diff holds only this task.
- The branch was not on origin before this gate; I pushed it (no new commits). `gh pr edit` failed on a GitHub GraphQL deprecation error (Projects classic), so I set the body with `gh api -X PATCH repos/.../pulls/36`. The PR is a draft, base `main`, head SHA d2a294f.

## Non-blocking notes

- `clean` relies on the design rule that it runs under the project's manager lock while none of that project's agents run. A concurrent same-slug `task`/`scratch` create would lose its tmp dir. The prompt change that wires `clean` into `run`/`drive`/`babysit` (ENG-006) must call it before any agent launches.
- Merge risk is rated `high` to match the PR for ENG-003 (#33): `allow.sh` always-allows `checkout.sh`, so `clean` adds an unprompted bulk delete. No `criticalPaths` entry covers `scripts/checkout.sh`. Consider adding one, symbols `read_rows`, `judge_checkout`, `clear_scratch_path`.
- ENG-005 (`tested`, adds `convert` to the same script) will likely conflict with this branch in `scripts/checkout.sh` (header and dispatch). Whichever merges second needs a rebase.
- `test_task_checkouts_are_judged_by_path_and_graph_rows` asserts survival on disk for only 5 of the 7 kept checkouts (`eng-rework` and `eng-draft` are checked only through the printed lines). This is minor, since a removal would also print `removed`.
- The ticket's unverified assumption about `git checkout --detach` no longer applies: the implementer uses `update-ref --no-deref` plus `reset --hard`. It is kept in Preview checks with that note.
- The `gh pr edit` GraphQL failure (Projects classic deprecation) will hit any agent that edits PR bodies through `gh pr edit` on this gh version. Engine follow-up: fall back to `gh api -X PATCH .../pulls/<n> -F body=@file`.
