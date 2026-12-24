# ENG-323 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-323-rebase-py-gh-cause-line.md

Summary: Bug, standalone, component scripts, risk standard, LOC about 5. `Rebase.list_prs` in scripts/rebase.py (read on branch eng-284-port-rebase, tip 6933ff67) builds the cause as `first_line(said + (prs or "exited non-zero"))`, so a stderr-only gh failure prints `gh: auth requiredexited non-zero`. The fix takes the cause from one source: stderr, else stdout, else the fallback. The spec also covers the stderr-plus-stdout fusion. Four criteria, with a regression test in tests/acceptance/test_rebase.py that fails at the base. The existing gh-failure tests assert only the exit code, so none of them depends on the change. The `git rebase` and `push` fallbacks substitute rather than concatenate, so they are not affected.

Depends on ENG-284 (the file is not at origin/main) and ENG-320 (it edits the same file and test file).

Diagrams: none (single-component, no diagram required). Open questions: none.

Lint: `ticket-lint.py` still reports two `path` errors, because `scripts/rebase.py` does not exist at origin/main until ENG-284 integrates. That is expected and is the reason for `Depends on ENG-284`. The README sibling-overlap warnings went away once Scope stopped naming README.md. The ENG-320 overlap is resolved by the dependency.

## Proposed docs item

Title: `Document how rebase.py reports a failed gh pr list`. Code: scripts/rebase.py:Rebase.list_prs. Claim the doc must add: the failure line's cause is gh's first stderr line, else its first stdout line, else `exited non-zero`.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-323-rebase-py-gh-cause-line.md
risk: standard
questions: 0
