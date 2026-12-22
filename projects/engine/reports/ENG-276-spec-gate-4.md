# ENG-276 spec-gate (report 4)

Read at `origin/main`. Ticket lint reported no errors. Its warnings are sibling-overlap warnings only.

## Notes

- The sibling-overlap warnings (ENG-269 to ENG-273, ENG-277 to ENG-279, on `commands/upgrade.md`, `references/manage/*.md`, `gate.py`, `open-pr.py`, `allow.py`, `automerge.py`, `merge.sh`, `test_automerge.py`). Each overlap is a one-line script-name mention in a shared doc or docstring. The edits are textual and independent, so the tickets can run in parallel; whoever merges second rebases.
- The gap from report 2 (`test_plugin_callers.py`) is closed. Scope 3 names the test and states the rule that a form runs only when its file exists. It also adds the `(respec 1)` criterion. I read `PrintedTest.ROWS` and `plugin_with` at the base and they match the ticket's description: five `checks-evidence` rows, and the `py` form removes `<callee>.sh`.
- The base `checks-evidence.sh` still calls `ci-wait.sh` and prints `ci-wait.sh exited`. ENG-275 Scope edits exactly that (call line, message, and the both-prefix `sed`), and it is a listed dependency. The ticket's "base already holds the port edits" is correct once ENG-275 is integrated. ENG-275 also edits the `ci-wait.sh exited 1` expected line in `test_required_checks_end_to_end.py`, so this ticket's edit to that file is the docstring only. Implementers should expect that.
- Doc sites found by search match the ticket's list: `commands/upgrade.md`, `references/manage/{drive,merge,prs}.md`, and the docstrings in `babysit.py`, `gate.py`, `open-pr.py`, and `merge.sh`. The tests that name the script are `test_automerge.py` (lines 502 and 531), `test_babysit.py`, `test_gate.py`, `test_open_pr.py`, `test_checks_evidence.py`, `test_plugin_callers.py`, and `test_required_checks_end_to_end.py`. `allow.py:56` already emits both forms. `modelcheck.py` `BASE_NAMES` holds the bare name only, so it needs no edit. No hits under `agents/`, `pipelines/`, `docs/`, `README.md`, or `templates/`.
- The port should match the usage digits with `re.fullmatch` and `re.ASCII`, not `$`, which Python lets match before a trailing newline. The ticket already says "ASCII digits".

## Verdict
verdict: READY
