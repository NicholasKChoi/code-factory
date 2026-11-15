# ENG-002 implementer report 1

- Branch: eng-002-acceptance-cases-lock-graph-discovery, tip b26c3c02291dab22877f4e03b0ad579eb47a74da
- Worktree: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-002-acceptance-cases-lock-graph-discovery
- Status: needs_review

## Files
- tests/acceptance/test_lock.py: owner, lease, force, phase, release, drive-pass, status, renew/end cases; exit-code table (`LockExitCodeTest.test_exit_codes`); shared `LockCase` helpers.
- tests/acceptance/test_graph.py: get/set/add/list/archive, dependency refusal, rejected-input table, missing id.
- tests/acceptance/test_discovery.py: due/record cases.
- CHANGELOG.md: Unreleased entry.
No script, template, fixture, or other change. README.md and docs/guide.md mention nothing about which scripts have acceptance cases (grep checked).

## Tests
- `python3 -m unittest discover -s tests/acceptance`: Ran 60, OK (expected failures=1). The ENG-001 tests are unchanged and pass.
- `python3 -m unittest discover -s bot/tests`: 67 run, OK (skipped=18).
- Invariants encoded: lock held/lapsed/force/non-holder/drive-pass semantics with precondition asserted before each mutation and a lock-file existence check under the fixture XDG_STATE_HOME; graph files byte-identical after rejected ops, archive header written once; discovery per-scanner printed output, `docs` SHA rule after backdating `at`, `standalone` gh exit code honored.
- Lock calls use `run(env=...)`, which overlays `Scratch.env` (read in fixture.py), so no `{**s.env}` was needed. A lapse is made by backdating `renewedEpoch` in the lock file, not by changing the lease env.
- Pre-existing tests edited: none.
- Pinned outputs: `HELD ` prefix and exit 3; `NOT HELD` prefix; `RELEASED (kept by the drive loop)`; `get` prints 14 columns; archive header text.

## Finding (BACKLOG candidate)
`scripts/graph.sh` `list` with no column arguments exits 1 with `unknown column: ` because `printf '%s\037' "$@"` with no args emits one empty arg, so awk sees `na=1`. This contradicts the header line `graph.sh <TASK-GRAPH.md> list [col ...]`. Marked `@unittest.expectedFailure` in `test_graph.py:test_list_without_columns_prints_ids`. The other graph tests use `list id`.

## Mutation checks (each applied to a script, tests run, then `git checkout` of the script; worktree clean afterward)
- lock.sh: `--force`/HELD condition -> `if False` fails test_second_owner_is_held_while_lease_is_live; phase `not mine` -> `if False` fails test_phase_by_non_holder_exits_3_and_keeps_phase; `PASS and mine` -> `if False` fails test_release_under_drive_pass_keeps_the_loops_lock; `live()` always true fails the lapse/status/renew tests; `end` not removing fails test_end_drops_only_the_named_owners_locks; mode not updated fails test_reacquire_by_holder_updates_mode.
- graph.sh: unknown-column check removed fails the rejected-input table; "row exists" check removed fails the table; dependency check removed fails test_archive_refused_while_live_row_depends_on_it; header always rewritten fails test_archive_moves_row_and_writes_header_once; pipe check broken fails the pipe cases in the table (a bad first mutation attempt was redone).
- discovery.sh: sha equality broken fails test_docs_waits_for_the_base_to_advance; gh exit code ignored fails test_standalone_not_early_for_an_older_issue_or_failing_gh; empty interval ignored fails the empty-interval test; marks merge dropped fails test_record_stamps_at_and_sha_and_merges_marks; unknown-scanner check removed fails test_record_rejects_bad_input_without_writing_state.
- Not mutation-checked: lock `phase` recording the new text, `renew` for another owner, and `status <project>` filtering, which are covered by assertions I did not break individually.

## Build / lint
- Lint command (`bash -n` on scripts and migrations, `py_compile` on bot, scripts, tests/acceptance): exit 0. No build or codegen set.
- Doc claims: the CHANGELOG entry, which matches the tests (the expected-failure sentence is true of graph.sh `list` per the finding above).

## Invariants and assumptions
- No INVARIANTS regressions: no non-test file touched. No unverified assumptions added.
- Out-of-scope findings: the `list` finding above only.
