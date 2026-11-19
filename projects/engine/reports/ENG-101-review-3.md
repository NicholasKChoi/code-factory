# ENG-101 review 3

- Branch eng-101-control-py-status, tip 0f1d095a5ad60e4713dc31024fe3d9d8fb563972, base origin/main (full review, not delta).
- Verdict: **REQUEST CHANGES**

## Blocking findings

1. `tests/acceptance/test_control.py:455-462` (test_last_drive_uses_the_newest_log_by_name) - test - The test cannot fail if the newest log is picked by mtime instead of by name. The fixture writes `drive-20261118-1000.md` last, so it is both newest by name and newest by mtime. The ticket requires "A test fails if the newest log is chosen by anything but name", and the implementer's mutation record only tried "oldest log chosen". - Why it matters: an mtime-based pick (a touched or copied log, a restore) would show the wrong drive, and nothing would catch it. - Direction: write the logs so that mtime order disagrees with name order, and assert that first. After writing the three logs, call `os.utime(<reports>/drive-20261118-1000.md, (1_000_000_000, 1_000_000_000))`. Then add a precondition assertion that the file with the largest `os.path.getmtime` in `reports/` is not `drive-20261118-1000.md`. Production change it must fail on: in `scripts/control.py:228`, change `names = sorted(n for n in os.listdir(reports) if DRIVE_LOG.match(n))` to sort by `key=lambda n: os.path.getmtime(os.path.join(reports, n))`. Precondition: the 1000 log's mtime is older than the other two. Before the fix, both the mutation and the code print `Last drive: 2026-11-18 10:00, running or interrupted (2 passes so far)`, so the test passes. After the fix, the mutation picks `drive-20261117-2300.md` and prints `Last drive: 2026-11-17 23:00, 1 passes, drained, cost $-`, which fails the assertEqual.

2. `scripts/control.py:23` - contract (text) - The exit-1 header line the diff edited reads `1  unexpected failure (drive: lock.sh status failed; file or drive: a write raised OSError)`. But `file` also exits 1 when reading PROJECT.md raises OSError (`control.py:132-135`, `raise Failed("read PROJECT.md", e)`). That is a read, not a write. The implementer's Doc claim "file raises Failed only on writes" is false for the same reason. - Why it matters: a caller reading the contract would not expect exit 1 from a PROJECT.md read failure. - Direction: replace the line verbatim with:
   `  1  unexpected failure (drive: lock.sh status failed; file or drive: a write raised OSError; file: reading PROJECT.md raised OSError)`
   Facts the replacement must keep: drive exits 1 when lock.sh status fails; file and drive exit 1 when a write raises OSError.

## Spec gaps

None.

## Acceptance criteria

1. Tasks order, unknown last, zero counts omitted, Ready in graph order, empty graph gives `none`: **pass**. test_tasks_follow_the_fixed_order... uses unsorted input with `zeta` before `alpha`. Printing zero counts would add `spec_ready 0` and fail the assertEqual.
2. Manager none, or the holder summary for interactive and drive locks, compared with lock.sh's HELD text: **pass**. test_manager_line... compares against `held_summary()` (lock.sh acquire refusal stdout) in both subtests.
3. Board counts, blocks shown or omitted, queued plus answered counts as answered, `Board: none`, 10-line cap with `… and 2 more`, 100-character cut: **pass**. test_board_counts_and_open_items expects `3 open, 1 queued, 2 answered`; Q5 is queued and answered. Q6 is `q`*99+`…`.
4. Last drive: **fail** (finding 1: picking by mtime instead of by name is not caught). The other cases pass: running or interrupted with its pass count, `stopped:` reason, cap line, last stopped line wins, drained, cost `-`, `hit the usage limit` and `skipped` lines not counted, no `reports/`, empty `reports/`.
5. Trim: **pass**. test_over_cap... checks the dropped Ready count against the kept ids. test_open_items_drop_one_by_one... checks that items drop one at a time (slack below one item line), that `… and <n> more` is right, and that no Ready id is dropped while items remain. Every status() call asserts stdout is at most 1900. The last-resort cut has its own test.
6. Section failure: **pass**. TASK-GRAPH.md and QUESTIONS.md are chmod 000 (skipped as root). Tasks, Ready, and Board are unavailable, no Q lines print, and Manager and Last drive still print. With `XDG_STATE_HOME` under a regular file, status prints Manager unavailable with exit 0 and `drive` exits 1.
7. Read-only: **pass**. test_status_reads_only... hashes `s.factory` (which holds the project) and `XDG_STATE_HOME` with and without a held lock, runs `lock.sh status` before taking the hashes, and checks that `lock.sh status` output is unchanged.
8. Symlink heading, not-a-project-dir exit 2, extra argument exits 2, file/drive unchanged: **pass**. For status, only the missing-dir case is tested. The file case and the no-TASK-GRAPH.md case go through the same pre-dispatch check in `main()` (`control.py:302-304`), which InputTest covers for file and drive. ENG-100's file and drive tests are untouched apart from the allowed usage-row edit.
9. Repeat gives identical output: **pass** (test_project_dir_resolves_through_a_symlink_and_repeats_identically, run with no lock).
10. lint, unit, acceptance pass: lint **pass** (I ran it; shellcheck present, clean). unit and acceptance are **unverified** by me because review does not run them; the implementer records 509 acceptance and 91 unit passing.
11. No INVARIANTS.md regressions: **pass**.

## Pre-existing test edits

The only one is `InputTest.test_usage_errors_exit_2_before_reading_state`: the row `("status", ("status",))` became `("status with an argument", ("status", "now"))`. The ticket allows this because status is now valid. No other pre-existing assertion changed.

## Invariants touched

- Merging stays gated (`scripts/**`): **holds**. `status` makes no `gh` call and runs only `lock.sh status`, `graph.sh list status`, `board.parse` on a read, and a listdir and read of `reports/`.
- Rules agree across agents, Plugin paths stay portable, State upgrades are never skipped, No owner answer is lost: none of their paths are touched. No prompt mentions control.py.

## Spec checklist

- Contracts: the status line forms and the TASK_ORDER list match design M2 Status format exactly. The holder summary reuses `holder_summary` and `lock_holder`, and PROJECT_DIR validation is reused.
- Scope: no bot, lock.sh, graph.sh, board.py, or drive-loop.sh change, and no gh call. Constants (100, 10, 1900, the status order) all come from the ticket or design.
- Naming: no issues.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty and there is no browser UI.

## Non-blocking notes

- `tests/acceptance/test_control.py` test_not_a_project_dir_exits_2 repeats one row of the existing `InputTest.test_not_a_project_dir_exits_2_and_writes_nothing` table. Adding `("status",)` to that table's `for args in (("drive",), ("file", "bug", "x"))` would cover all three not-a-project cases for status in the house table style, and the separate test could then be deleted.
- `reports/` with only non-`drive-*` files is not tested; the empty-dir case stands in for it. Dropping the `DRIVE_LOG` filter is not caught. It is low risk because the code sorts by name and `drive-` sorts after the uppercase report names.
- In the trimmed form, the cut keeps 1899 characters of text so that stdout with its newline is at most 1900. This is stricter than the ticket by one character and matches the existing `fit`.
- As a smoke check, I ran `control.py <engine PROJECT_DIR> status` against the live engine project (read-only). The output was well formed and exit was 0.

## Checklist (REPO.md Review checklist)

- Every diff: no REPO.md field change, no migration needed, and the CHANGELOG `## Unreleased` entry matches the whole branch diff.
- Scripts: the usage header matches argparse. The exit-1 line is finding 2. The script runs no git commands and has no destructive steps. It runs `bash` from PATH, which the design gives the bot through its systemd `Environment=PATH`.
- Engine prompts, Bot, Hook: not touched.

## Coverage

Reviewed: `scripts/control.py` (whole file), `tests/acceptance/test_control.py` (the diff plus the ControlCase helpers and InputTest), `CHANGELOG.md`. For context I also read `bot/board.py` parse and the list state rule, `scripts/graph.sh` list output, and design M2 Contracts. LSP was not available. I did not run the unit or acceptance suites (review gate rule).
