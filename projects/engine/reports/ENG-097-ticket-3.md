# ENG-097 ticket re-spec (report 3)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-097-merge-message-pr-json-over-stdin.md
Lint: `ticket-lint.py` passes with no output.

## Summary

ENG-097, "Read the PR JSON in merge-message.sh from stdin, not an argument" (Bug, scripts, standard
risk, about 20 LOC, no dependencies, Milestone none). Re-spec 1 folds in all three spec-gate-2 gaps:

1. Non-ASCII criterion (gap 1): rewritten so it can fail. The stub writes raw UTF-8 JSON, and the
   test runs where Python's default stdio encoding is not UTF-8, asserting both preconditions first.
   I checked the gate's proposed setup and it does not discriminate: on Python 3.12, `LC_ALL=C` turns
   on UTF-8 mode (`sys.stdin.encoding` stays `utf-8`). `PYTHONIOENCODING=ascii` gives ascii strict.
   Context records this, and the criterion says `LC_ALL=C` alone does not meet the precondition. Scope
   requires explicit UTF-8 decoding of stdin and explicit UTF-8 output on stdout. Stdout is included
   because a locale-dependent stdout would break the same case.
2. Temp file (gap 2): the criterion now has a test that lists every file under the fixture's scratch
   root (which holds `TMPDIR`) before and after a run. After a success, the only new path is the body
   file. After both `PR read failed` variants (a failing gh, and invalid JSON), there is none. A new
   criterion also covers invalid or empty JSON on stdin ending in `PR read failed`.
3. Route (gap 3, decided by the manager): Scope requires
   `printf '%s' "$view" | python3 -c "$prog" "$project" "$pr" "$trailer"`, with no temp file and no
   trap. It notes that the roughly 110-line program is far below 128 KiB. The program reads all of
   stdin before any step that can exit, so no write to a closed pipe can happen under `pipefail`.

Criteria cover: the oversize body succeeds and fails at the base, the content matches the unpadded
body, non-ASCII under a non-UTF-8 stdio, CRLF unchanged, no new files, invalid JSON, bash -n and
shellcheck, the CHANGELOG, and invariants.

Diagrams: none (single component, not a control loop).
Open questions: none.
Overlap with other tickets: none found. `commands/manage.md` stays out of scope as before.
Branch work: none exists (TASK-GRAPH row has no branch).
