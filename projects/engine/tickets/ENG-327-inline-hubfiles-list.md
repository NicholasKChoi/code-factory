# ENG-327: Read a one-line `[a, b]` list in REPO.md `hubFiles` and `criticalPaths`

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: standard
- **Invariants**: Merging stays gated
- **Unverified assumptions**: none
- **LOC estimate**: 50 (`read_critical_paths` and the REPO.md check before linting in `scripts/ticket-lint.py`; the error path in `main` of `scripts/ticket-deps.py`)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #322

## Context

`read_critical_paths` in `scripts/ticket-lint.py` reads `hubFiles` (for `scripts/ticket-deps.py`) and `criticalPaths` (for the lint's `critical-path` rule), and silently drops whatever it does not recognize: a one-line `[a, b]` list yields nothing, and a `[]` inside the key line's comment empties the block list below it. So `ticket-deps.py` adds dependencies for hub files and the lint skips critical files without a word, although `templates/REPO.md` ships both fields in the one-line form an owner is likely to fill in, and PROJECT.md Decisions says hand readers of REPO.md reject any form they do not know. The existing tests missed it because they fill the lists only in block form (`BLOCK_HUBS` in `tests/acceptance/test_ticket_deps.py`, `REPO_MD` in `tests/acceptance/test_ticket_lint_spec.py`).

Docs: none, `Document hubFiles and criticalPaths in the guide`

## Scope

`scripts/ticket-lint.py`, `read_critical_paths`, for either field:

- **Key line**: only the text before a comment decides the form; a comment starts at a `#` that follows whitespace. The accepted values are:
  - nothing: the block form follows, or the list is empty;
  - `[]`, or an empty quoted string (the REPO.md header says `""` disables a field): the empty list;
  - a flat one-line list of paths, each bare or in matching single or double quotes: those paths, with no symbols. A path holds no whitespace, as in the block form; glob characters are allowed.
- **Block form**: bare strings, `- path:` entries, and one-line `symbols:` lists read as they do now. Blank lines and comment lines are skipped at any indentation (today a comment at column 0 ends the list). Other keys of an entry (`why:`) and their continuation lines are still ignored.
- **Everything else is rejected**, never skipped or partly read. On the key line: a scalar, an unclosed or multi-line list, a list with an empty item or a path that holds whitespace, a nested list, a mapping, and text after the closing bracket. In the block: a `- ` line that gives no path (such as `- {path: a}`), a `- ` entry at column 0, text before the first entry, and a `symbols:` value that is not a one-line list. The error names the REPO.md path, the field, and the text found.
- `scripts/required-checks.py` (`flow`, `item`, `fail`) is the nearest reader to follow for parsing. It is not changed.

What each caller does with a rejected list:

- `scripts/ticket-lint.py`: with `--spec` and a REPO.md, `criticalPaths` is checked before any ticket is linted, whatever the tickets' Risk. A rejected list prints one `ticket-lint: ` line to stderr, nothing to stdout, and exits 2, as its other unreadable inputs do. Without `--spec` the field is not read, as now.
- `scripts/ticket-deps.py`, `main`: a rejected `hubFiles` prints one `ticket-deps.py: ` line to stderr, nothing to stdout, leaves the ticket file unchanged, and exits 1, as for an unreadable graph.
- Each script rejects only the field it reads. `scripts/run-pass.py` needs no change: it already hands off a lint that exits non-zero with its stderr line, and logs a failed `ticket-deps.py` as an `issue:`.

Text the change makes untrue:

- `scripts/ticket-lint.py` header: what exits 2, and the closing sentence on where `criticalPaths` comes from. The `read_critical_paths` docstring: the forms it reads, and that it rejects the rest.
- `scripts/ticket-deps.py` header: the `hubFiles` sentence and the exit 1 causes.

Tests:

- New cases go in `tests/acceptance/test_ticket_deps.py` and `tests/acceptance/test_ticket_lint_spec.py`. They include an empty quoted string still reading as the empty list, so the rejection does not reach it.
- Existing tests keep their assertions; the search of the unit and acceptance tests found none that depends on an unrecognized form being ignored.

**Out of scope:** reading multi-line flow lists, mappings, or block-form `symbols:` (they are rejected); `scripts/required-checks.py`; templates, migrations, and any state dir's REPO.md.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] With `hubFiles` written as a non-empty one-line list, holding quoted and unquoted entries and followed by a comment, `ticket-deps.py` adds no dependency for a shared file that the list names, whether the share comes from the other row's ticket Scope or from its PR's files. A shared file the list does not name still adds one. A test covers this and fails at the base.
- [ ] With `criticalPaths` written as a one-line list of paths, `ticket-lint.py --spec` reports the `critical-path` error for a ticket below `high` whose Scope names a listed file. A test covers this and fails at the base.
- [ ] A `hubFiles` block list is still read when its key line carries a comment containing brackets (such as `# [] when none`), and when a comment at column 0 sits above its entries: its files add no dependency. A test covers both and fails at the base. (respec 1)
- [ ] With `hubFiles` in a form Scope rejects, `ticket-deps.py` exits 1, prints nothing to stdout, leaves the ticket file's bytes unchanged although another open row shares a file with it, and its stderr names REPO.md, `hubFiles`, and the text found. A table test covers each rejected key-line form and each rejected block form that Scope lists, and fails at the base. (respec 1)
- [ ] With `criticalPaths` in a rejected form, `ticket-lint.py --spec` exits 2 with nothing on stdout, and its stderr names REPO.md, `criticalPaths`, and the text found, for a `standard` and for a `high` ticket, also when the ticket has a lint error of its own. A test covers a scalar, a mapping, and a multi-line list, and fails at the base. (respec 1)
- [ ] A rejected form in one field does not stop the script that reads only the other: with both fields rejected, each script's stderr names its own field and not the other. A test covers this and fails at the base. (respec 1)
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-31

- Underspecified: Out of scope excluded an error for unrecognized list forms, against the PROJECT.md Decision that hand readers of REPO.md reject any form they do not know, so a mapping, scalar, or multi-line list would still have been read as no paths.
- Changed: Scope lists the accepted forms and rejects the rest, on the key line and in the block, and states each caller's output and exit code; criteria cover the rejection in both scripts.
- No branch exists, so no earlier work is affected.
