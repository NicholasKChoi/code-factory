# ENG-327 ticket (re-spec 1)

Ticket: `/home/user/code-factory/.claude/code-factory/projects/engine/tickets/ENG-327-inline-hubfiles-list.md`

**Read a one-line `[a, b]` list in REPO.md `hubFiles` and `criticalPaths`.** Bug, component `scripts`, priority high, risk standard, about 50 lines (was 10), depends on nothing. Read at `origin/main` 0199545. Criteria cover: the one-line form in both scripts, a block list with brackets in its key-line comment or a comment at column 0, rejection of unknown forms in `ticket-deps.py` and in `ticket-lint.py --spec`, and each script rejecting only its own field. No diagrams. No open questions. No overlap with open tickets.

## The gap and its cause

The first version put "reporting an error for an unrecognized list form" out of scope, although PROJECT.md Decisions (2026-11-23) says hand readers of REPO.md reject any form they do not know. My first report noted that conflict and wrongly left it as a follow-up.

The rejection is now in Scope:

- `ticket-deps.py`: one stderr line, exit 1, ticket file unchanged.
- `ticket-lint.py --spec`: one stderr line, nothing on stdout, exit 2, checked before linting whatever the Risk.

Both match how each script already treats unreadable input. `scripts/run-pass.py` handles both exits today and needs no change.

## Wider than the finding

I ran the base `read_critical_paths` on 14 sample lists. The same silent loss happens below the key line, so Scope rejects those forms too:

- Entries at column 0 and `- {path: a}` entries are dropped.
- An entry whose first key is not `path:` is dropped.
- A block-form `symbols:` list is misread as extra paths.

A comment at column 0 ends the list early (from reading the code, not run). Scope has it skipped instead.

`""` stays accepted as the empty list, because the REPO.md header says an empty string disables a field.

For the manager: a repo whose REPO.md uses a rejected form will see the lint and the dependency call fail after this merges, where they passed silently before. This project's own REPO.md and the template use only accepted forms, by reading.

## Checks

- `ticket-lint.py --graph --spec` on the final ticket exits 0 with no output.
- Search of prompts, docs, scripts, and tests for both field names, the function, and the rule name: the texts made untrue are the two script headers and the function's docstring, all in Scope. `templates/REPO.md` and the pipelines stay true. No existing test depends on an unknown form being ignored.
- The new criteria were judged to fail at the base from the code and the sample run. No test was written or run.
- Risk stays standard: neither script is a `criticalPaths` file, and callers already handle both exit codes.
- Docs item: `Document hubFiles and criticalPaths in the guide` is already in BACKLOG.md from the first report, so it is not proposed again.

## Verdict
verdict: WRITTEN
ticket: /home/user/code-factory/.claude/code-factory/projects/engine/tickets/ENG-327-inline-hubfiles-list.md
risk: standard
questions: 0
