# ENG-101 implementer report 2

- Ticket ENG-101, branch eng-101-control-py-status, tip 0f1d095a5ad60e4713dc31024fe3d9d8fb563972, base origin/main (e4260e1, contains ENG-100).
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-101-control-py-status
- Status: needs_review

## Files
- scripts/control.py: `status` subcommand (one function per section: manager_lines, graph_rows/tasks_line/ready_ids/ready_line, board_section, last_drive_lines; trimmed, status); header usage updated.
- tests/acceptance/test_control.py: `StatusTest` (14 tests); InputTest usage-error row `("status", ("status",))` changed to `("status with an argument", ("status", "now"))`.
- CHANGELOG.md: Unreleased entry.

## Tests
- test_control: 33 pass. Full acceptance (`discover -s tests/acceptance`): 509 pass. bot unit: 91 ok (21 skipped, discord.py absent). Lint (bash -n, py_compile, shellcheck): clean. No codegen/build configured.
- Invariants: status makes no gh call and never touches PRs (read-only hash test, no gh anywhere in the code).

## Pre-existing test edited
- test_control.py:InputTest.test_usage_errors_exit_2_before_reading_state: the `status` no-args row (pinned exit 2) became `status` with an extra argument (still exit 2); allowed by the ticket (status now valid).

## Doc claims
- control.py header: "status prints where the project stands: manager lock, task counts, ready ids, question board, and the newest drive log. It only reads: no file is written and no manager lock is taken." True: status() calls only lock.sh status, graph.sh list, board.parse on a read file, listdir/read of reports.
- Header exit 0 line "status printed its summary" and exit 1 now scoped to drive/file: lock.sh failure is exit 1 only in drive (`drive` -> lock_holder raises Failed); file raises Failed only on writes. Correct per main().
- CHANGELOG entry: matches the diff ("drops open items, then ready ids"; "Nothing runs it yet except by hand").

## Mutation checks (script /tmp/mut-eng101.py applies a break to scripts/control.py, runs the named test, restores)
Each failed on its own assertion, all undone:
- Tasks order dropped / unknown status first / zero-count `none` / Ready order reversed / `Ready: none` dropped -> test_tasks_follow_the_fixed_order... (own assertEqual each).
- Manager `none running` text, holder summary replaced by raw dict -> test_manager_line... (both subtests interactive and drive).
- Board: queued-before-answered precedence, `; blocks` always shown, cut at 100 not 99+`…`, `Board: none` replaced -> test_board_counts_and_open_items; open cap 11, wrong `more` count -> test_board_shows_ten...
- Last drive: oldest log chosen (name selection and file read), pass regex loosened (counted `pass N hit...`/`skipped`), missing reports -> unavailable, empty `names` check removed -> test_last_drive_uses_the_newest_log_by_name; outcome losing cap text, first-vs-last stopped line, `drained`, cost `-` -> test_last_drive_finished_outcome_and_cost (rows stopped reason, cap, last stopped wins, drained and no cost).
- Trim: ready trimmed before items, ready count off by one, ready trim removed -> test_over_cap...; items dropped two at a time -> test_open_items_drop_one_by_one... (first attempt of the test passed this mutation; test rewritten to several ready counts and a slack assertion, then failed it); last-resort cut removed -> test_manager_phase_that_fills_the_cap_is_cut.
- Failures: graph exception not caught, Ready not unavailable, Board OSError not caught -> test_unreadable_sources...; Manager failure raised -> test_lock_status_failure...
- Read-only: status acquiring the lock, status writing a file -> test_status_reads_only_and_leaves_a_held_lock_alone.
- Heading not basename, nondeterministic output -> test_project_dir_resolves_through_a_symlink_and_repeats_identically.
- Not mutated: not-a-project-dir test and the extra-argument usage row (argparse behavior, unchanged paths). The `drive` exit 1 assertion in test_lock_status_failure... covers existing code, not mutated.

## Notes
- Cap: output counts the trailing newline, so text is held to 1899 characters (stdout at most 1900), matching existing `fit`. Ticket says 1900 for the text; mine is one stricter.
- Ready trim form when ids dropped: `Ready: A, B, …, and <n> more` (all dropped: `Ready: …, and <n> more`).
- Unavailable text for Manager includes the step: `Manager: unavailable (lock.sh status: <error>)`; Tasks/Ready: `unavailable (graph.sh: <error>)`.
- Unverified assumptions: none added beyond the ticket's (drive log fixtures are hand-written).
- Bug-ticket sections: n/a (Feature).

## Out-of-scope findings
- None.
