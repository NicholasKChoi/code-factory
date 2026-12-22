# ENG-276 ticket (report 3, re-spec)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-276-port-checks-evidence.md`

Re-spec for the one `[mechanical]` gap in spec-gate report 2: `tests/acceptance/test_plugin_callers.py` was unnamed. Its `PrintedTest` has five `checks-evidence` rows. For the `py` form it runs `os.remove(<callee>.sh)`, which raises once the `.sh` is deleted. Its `sh` form expects `bash …checks-evidence.sh`.

Changes:
- Scope 3 now names `test_plugin_callers.py`. The rule: a form runs only when the file it names exists, so a callee whose `.sh` is gone runs only the `py` form and nothing is removed. The test decides from the files present, so ENG-274 and ENG-275 callees follow the same rule.
- A `(respec 1)` criterion was added for this.
- A `## Re-spec 1` section was appended.

Pattern search: only `PrintedTest.ROWS` in this test names `checks-evidence`. `CallerTest` has no `checks-evidence` stub; its `ci-wait.sh` text belongs to the ci-wait port. `modelcheck.py` only lists the script name.

Lint: no errors. The warnings are for files the ticket creates. I did not rerun the sibling-overlap check, and spec-gate report 2 had found it clear to run in parallel. I ran no diagrams or scratch checkouts.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-276-port-checks-evidence.md
risk: standard
questions: 0
