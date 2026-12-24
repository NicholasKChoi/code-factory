# Tech-lead gate: batch ENG-284-ENG-284

## Decision

No blockers and no untested hotspots. I opened the draft PR.

- https://github.com/NicholasKChoi/code-factory/pull/401, base `main`, `new`, head `6933ff67968ac6dd1f7fbaaee68942120436ae0d`

### Merge risk
**high** - the script force-pushes open PR branches, an external side effect that reverting the code does not undo

### Review focus
- [`scripts/rebase.py:578-601`](https://github.com/NicholasKChoi/code-factory/pull/401/files#diff-ad8c8eb57013e33f701434cb83b232d6a4eef61983bcaef8aadaabfdee89e199R578-R601) - a push before the whole stack check finishes, or a lease without the step-1 tip, force-pushes over a branch a human or another run moved - check `check_prs`, `check_graph`, and `check_commits` all finish before the loop, and `push` passes `tips[i]` as the lease value - pinned by [`tests/acceptance/test_rebase.py`: test_base_mismatch_fires_before_any_push](https://github.com/NicholasKChoi/code-factory/pull/401/files#diff-a561ee3410c7f90fd86636978f37873c754c074e37076bba815840c62cd4959cR296-R305) and [test_lease_rejects_a_child_moved_after_the_fetch](https://github.com/NicholasKChoi/code-factory/pull/401/files#diff-a561ee3410c7f90fd86636978f37873c754c074e37076bba815840c62cd4959cR363-R369)
- [`scripts/rebase.py:475-516`](https://github.com/NicholasKChoi/code-factory/pull/401/files#diff-ad8c8eb57013e33f701434cb83b232d6a4eef61983bcaef8aadaabfdee89e199R475-R516) - a verify that accepts a replay with a lost or altered commit force-pushes a branch missing work - check the match is on author, email, date, and the whole message in order, and that any git failure in it returns a non-empty reason - pinned by [`tests/acceptance/test_rebase.py`: test_verify_matches_author_author_date_and_whole_message_not_the_subject](https://github.com/NicholasKChoi/code-factory/pull/401/files#diff-a561ee3410c7f90fd86636978f37873c754c074e37076bba815840c62cd4959cR328-R348)
- [`scripts/rebase.py:180-204`](https://github.com/NicholasKChoi/code-factory/pull/401/files#diff-ad8c8eb57013e33f701434cb83b232d6a4eef61983bcaef8aadaabfdee89e199R180-R204) - a signal handled wrongly leaves the scratch checkout behind or drops the `action:` line the manager routes on - check a signal while a child process runs takes effect only after that child exits, and the run then goes through cleanup - pinned by [`tests/acceptance/test_rebase.py`: test_the_action_line_is_printed_on_a_signal_exit](https://github.com/NicholasKChoi/code-factory/pull/401/files#diff-a561ee3410c7f90fd86636978f37873c754c074e37076bba815840c62cd4959cR868-R886)

## What I reviewed

- Commit range `753efc82..6933ff67` (9 commits, all ENG-284), base `origin/main` at `753efc82`.
- Files: `scripts/rebase.py` (new), `scripts/rebase.sh` (deleted), `scripts/rebases.py`, `agents/rebase.md`, `agents/tech-lead.md`, `commands/init.md`, `commands/manage.md`, `commands/upgrade.md`, `docs/guide.md`, `references/manage/prs.md`, `references/manage/rework.md`, and the tests and model (`tests/acceptance/models/rebase.json`, `test_rebase_model.py`, `test_rebase.py`, `test_rebases.py`, `test_allow_coverage.py`).
- Reviewable LoC: +661/-468, not counting the model JSON and the tests.
- I compared the port with the base `rebase.sh` step by step: argument parsing, the REPO.md field reader, the stack check (PR rules, graph rule, commit rules), replay, verify, the push lease, the head record, cleanup, and the signal and exception exits. I found no change in behavior.
- Invariants:
  - Merging stays gated: the script still has no `gh pr create`, `ready`, or `merge`.
  - Rules agree: no `rebase.sh` is left in `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `scripts/`, `bot/`, `hooks/`, or `templates/`.
  - Plugin paths: call lines keep `${CLAUDE_PLUGIN_ROOT}`.
  - State upgrades: no state format or REPO.md field changes.
- `rebases.py` reaches the new script through `plugin.script_cmd`. `allow.py` WITH_PRS names the `rebase` script, so it covers the `.py` form.

## Non-blocking notes

- A SIGINT or SIGTERM that arrives while `push.py` runs ends the run after that push has landed. It ends before the `pushed` line and the head record, so the caller does not learn the new head. This is the same as `rebase.sh`, whose deferred `trap 'exit 1'` behaves the same way; the port keeps it on purpose. It could be a BACKLOG follow-up.
- A signal that arrives while `checkout.py scratch` runs ends the run before `dir` is set, so the scratch just created is not removed. `rebase.sh` behaves the same way.
- `check_prs` catches any unexpected exception and reads it as base-mismatch child 0 with an empty cause. This mirrors how `rebase.sh` read a heredoc that exited 1. No production input that triggers it was found.

## Verdict
verdict: OPENED
pr: ENG-284 401 6933ff67968ac6dd1f7fbaaee68942120436ae0d new
