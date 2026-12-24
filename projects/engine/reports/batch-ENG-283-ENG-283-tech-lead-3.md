# Tech-lead: batch ENG-283-ENG-283

## Decision

No blockers and no untested hotspots, so I opened the draft PR.

## Opened PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/399
  - base: `main`
  - new
  - head: `6f40e0a432649ecca1ab39ff664f3654087d7c71`

## Merge risk
**high** - it rewrites the `criticalPaths` symbols `read_rows`, `judge_checkout`, and `clear_scratch_path` that decide which checkouts get deleted, and it deletes `checkout.sh` and changes the stderr prefix, both of which existing consumers still read: installed allow rules (covered by migration 020) and prompts already loaded in a running session.

## Review focus
- [`scripts/checkout.py:1017-1061`](https://github.com/NicholasKChoi/code-factory/pull/399/files#diff-5afa1fe8246cfaad65709fa9a2f4195ee1a07bfce1f349cd2d93f41bcae1a83eR1017-R1061) - if a graph row is misread (fields split wrongly, a later archived row overriding a live one, or a failed read treated as no rows), `clean` deletes a live task checkout and its uncommitted work - check that the split uses two tabs and matches the old `rest`/`status` slicing, that a live row always wins, and that any non-zero `graph` exit stops before the first removal - pinned by [`tests/acceptance/test_checkout.py`: RowsTest.test_another_projects_unreadable_archive_exits_1_removing_nothing, test_a_live_row_here_keeps_a_branch_archived_in_a_project_read_later](https://github.com/NicholasKChoi/code-factory/pull/399/files#diff-6173be227183c758ee387210a8651b2b8d9cd819b81c9d257fa048a88316099aR2328-R2348)
- [`scripts/checkout.py:191-226`](https://github.com/NicholasKChoi/code-factory/pull/399/files#diff-5afa1fe8246cfaad65709fa9a2f4195ee1a07bfce1f349cd2d93f41bcae1a83eR191-R226) - a drive pass killed during a create could leave a `.tmp-*` clone or a running git behind, or exit without the cleanup in `main`'s `finally` - check that the handler forwards the signal only while a child runs, raises `SystemExit` once the child ends, and that `on_exit` still runs - pinned by [`tests/acceptance/test_checkout.py`: SignalTest.test_sigterm_during_the_clone_or_fetch_stops_git_and_removes_the_tmp_dir_and_any_new_parent](https://github.com/NicholasKChoi/code-factory/pull/399/files#diff-6173be227183c758ee387210a8651b2b8d9cd819b81c9d257fa048a88316099aR2490-R2517)
- [`scripts/checkout.py:483-515`](https://github.com/NicholasKChoi/code-factory/pull/399/files#diff-5afa1fe8246cfaad65709fa9a2f4195ee1a07bfce1f349cd2d93f41bcae1a83eR483-R515) - if a concurrent create's empty dir appears at the target, a plain `os.rename` would replace it silently, and two agents would then share one checkout - check that the `ctypes` `renameat2` call returns without moving on `EEXIST`, and that `move_into_place` reports `lost a race` whenever the tmp dir is still there - pinned by [`tests/acceptance/test_checkout.py`: MoveTest.test_the_move_never_replaces_an_empty_dir_that_appeared_at_the_target](https://github.com/NicholasKChoi/code-factory/pull/399/files#diff-6173be227183c758ee387210a8651b2b8d9cd819b81c9d257fa048a88316099aR2533-R2542)

## What I reviewed

- **Commits:** `421181e4..6f40e0a4` (merge-base = origin/main). There are two commits, `831f116b` (the port) and `6f40e0a4` (the simplify `rel_path` helper).
- **Files:** 38 files, +1776/-1165 in total. The reviewable part (scripts, prompts, docs) is +1384/-1119; the tests and model JSON are +392/-46.
- **Port:** I read `scripts/checkout.py` in full. I compared `kind_of`, `walk_checkouts`, `remove_path`, `clear_scratch_path`, `read_rows`, `judge_checkout`, `cmd_clean`, and `fetch_origin` against the base `checkout.sh`. Each decision a removal depends on matches the base and fails closed.
- **Callers and prompts:** I read the diffs of `rebase.sh`, `gate.py`, `rebases.py`, `run-pass.py`, `batch.py`, and `code-repo.py`, plus the prompt diffs.
- **Model:** `origin.commit` is `421181e4`, which is the PR base.
- **Leftover names:** `checkout.sh` remains only in the frozen `migrations/005-task-clones.sh` comment, which the ticket leaves out of scope.
- **Allow rule:** `allow.py` emits the unquoted `python3 <scripts>/checkout.py *` rule, which matches the new prompt call lines.
- **Merging stays gated:** the script's only gh call is `gh auth git-credential`, so the invariant holds.
- **Stack check:** passed. There is a single member, its diff holds only ENG-283 commits, and no PR existed for the branch before this run.

## Non-blocking notes

- `push.sh` is gone from the plugin: it was ported to `push.py` in 421181e4. `agents/tech-lead.md` on main still tells tech-lead to run `bash .../scripts/push.sh`, so I pushed with `python3 /home/choin/git/code-factory/scripts/push.py`. That stale call line belongs to the push.py port (ENG-281), not to this batch, but every tech-lead run will hit it until it is fixed.
- `scripts/checkout.py:191-201` is new behavior with no shell equivalent: the SIGTERM/SIGINT handler raises `SystemExit` at any Python statement when no child runs. In `convert_worktree`, a signal between `rm -f <p>/.git` and the `mv` of the clone's `.git` leaves the worktree without a `.git`, and `on_exit` then removes the tmp clone. The base had the same window through its EXIT trap, so I am not flagging it.
- The earlier gates' notes still stand. `https_form` is duplicated with `push.py`. A `renameat2` failure other than EEXIST is reported as `lost a race`. Only `OSError` is caught in `main`.
- The PR body's attribution line sits after the `cf-stack` footer. No script parses that footer.

## Verdict
verdict: OPENED
pr: ENG-283 399 6f40e0a432649ecca1ab39ff664f3654087d7c71 new
