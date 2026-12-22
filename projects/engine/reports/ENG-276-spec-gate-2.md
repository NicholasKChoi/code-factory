# ENG-276 spec-gate (report 2)

Read at `origin/main`. Ticket lint reported no errors. Its path warnings are for files the ticket creates. Its sibling-overlap warnings are listed under Notes.

## Notes

- Sibling-overlap warnings (ENG-289 through ENG-306, on `commands/upgrade.md`, `references/manage/*.md`, `gate.py`, `test_gate.py`, `allow.py`). Each overlap is a one-line mention of a script name in a shared doc or docstring. The edits are textual and independent, so the tickets can run in parallel at the cost of a rebase conflict at worst. The ENG-299 and ENG-300 overlap on `gate.py` and `test_gate.py` is the likeliest to conflict. Whoever merges second rebases.
- The base `checks-evidence.sh` still calls `ci-wait.sh` and prints `ci-wait.sh exited`. The ticket's claim that the base "already holds ci-wait's port edits" holds only once ENG-275 is integrated. ENG-275 is a listed dependency, so the ticket is consistent.
- Doc sites found by search match the ticket's list, plus `references/manage/prs.md:144` and `:195`, `commands/upgrade.md:40,49,56`, and `babysit.py:32,43`. The rule in Scope item 4 covers them all.
- The `test_checks_evidence.py` usage test passes `^[1-9][0-9]*$`-style input. The port should use `re.fullmatch` with `re.ASCII`, not `$`, which Python lets match before a trailing newline. The ticket already says "ASCII digits".

## Spec gaps

- Scope 3 / Acceptance criteria 56 - `tests/acceptance/test_plugin_callers.py` depends on `checks-evidence.sh` existing but is not named, and it is not covered by the "names the script" rule because it uses the bare name `checks-evidence`. `PrintedTest.ROWS` has five `checks-evidence` rows (gate, babysit x3, open-pr). `test_a_printed_command_starts_with_the_word_for_the_file_that_exists` runs each row in `sh` and `py` forms on a copy of the live `scripts/`. After the port, the `py` form's `os.remove(<callee>.sh)` raises FileNotFoundError, and the `sh` form expects `bash …checks-evidence.sh`, which resolves to `.py`. Criterion 56 ("pre-existing test not named keeps its assertions") would fail or force an unplanned edit. Fix: add `test_plugin_callers.py` to Scope 3, and state the rule that a row whose callee has been ported keeps only the `py` form (or the form that exists), with no `.sh` removal. Say how the test treats callees whose `.sh` is gone, so ENG-274 and ENG-275 follow the same rule. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
