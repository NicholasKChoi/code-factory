# ENG-327 spec gate

Verdict READY. Read at `origin/main` 0199545. `ticket-lint.py --graph --spec` exits 0 with no output. No scratch checkout was made and no test was run; behavior at the base was judged by reading.

The gap from the last gate (lines under a key line that already holds a value) is closed in Scope and in criterion 4. The scripts, functions, test constants and `run-pass.py` handling the ticket names match the code. `ticket-deps.py` and the `critical-path` rule are the only callers of `read_critical_paths`. A search of the unit and acceptance tests found no test that relies on an unrecognized form being ignored. The shipped `templates/REPO.md` forms and this factory's own `REPO.md` lists are accepted under Scope's rules. Risk `standard` matches: no `criticalPaths` entry or `strongModelTriggers` item applies.

## Notes

- An indented line without a dash after an entry (a path typed without its `- ` under `  - docs/guide.md`) is not a key or a key's continuation, so "everything else is rejected" covers it. Scope's block list does not name it, so add it as a row in criterion 4's table rather than ignoring every indented non-dash line.
- A lone `-` line with nothing after it should be treated as a `- ` line that gives no path, so it is rejected.
- `migrations/013-hub-files.sh` can insert `hubFiles: []` inside a `criticalPaths` block that has a blank line in it. The later entries would then sit under `hubFiles: []`. Today they are dropped silently; after this change `ticket-deps.py` rejects them. This is a possible backlog item, outside this ticket.
- The prompt callers of `ticket-lint.py --spec` (`agents/ticket.md`, `agents/spec-gate.md`, `commands/manage.md` Spec check) speak of lint errors only. A rejected `criticalPaths` exits 2 with a stderr line that a ticket agent cannot fix, since the fix is in `REPO.md`. This matches how other unreadable inputs behave now and does not block the ticket.

## Verdict
verdict: READY
