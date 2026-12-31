# ENG-327: Read a one-line `[a, b]` list in REPO.md `hubFiles` and `criticalPaths`

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: standard
- **Invariants**: Merging stays gated
- **Unverified assumptions**: none
- **LOC estimate**: 60 (`read_critical_paths` and the REPO.md check before linting in `scripts/ticket-lint.py`; the error path in `main` of `scripts/ticket-deps.py`)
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
- **Where the field ends**: at the next top-level key line (a word and `:` at column 0), the closing `---` of the front matter, or the end of the file. Every line up to there belongs to the field, whatever the key line holds (today `[]` returns at once, and any other column-0 line ends the list). Blank lines and comment lines are skipped at any indentation.
- **Lines under a key line that holds a value** (`[]`, an empty quoted string, or a one-line list): only blank and comment lines may follow. The shipped REPO.md template has this shape, with its commented-out entry, and it stays accepted.
- **Block form** (under a bare key): bare strings, `- path:` entries, and one-line `symbols:` lists read as they do now. Other keys of an entry (`why:`) and their continuation lines are still ignored, but a line whose first non-blank text is `- ` is always read as an entry, never as a continuation.
- **Everything else is rejected**, never skipped or partly read.
  - On the key line: a scalar, an unclosed or multi-line list, a list with an empty item or a path that holds whitespace, a nested list, a mapping, and text after the closing bracket.
  - Under a key line that holds a value: any line that is not blank or a comment (an uncommented `- ` entry, indented text, a flush-left path).
  - In the block: a `- ` line that gives no path (such as `- {path: a}`), a `- ` entry at column 0, any other column-0 line that is not a comment (a path typed flush left without its dash), indented text before the first entry, and a `symbols:` value that is not a one-line list.
  - A second key line for the same field in the front matter.
  - The error names the REPO.md path, the field, and the text found.
- `scripts/required-checks.py` (`flow`, `item`, `fail`) is the nearest reader to follow for parsing. It is not changed.

What each caller does with a rejected list:

- `scripts/ticket-lint.py`: with `--spec` and a REPO.md, `criticalPaths` is checked before any ticket is linted, whatever the tickets' Risk. A rejected list prints one `ticket-lint: ` line to stderr, nothing to stdout, and exits 2, as its other unreadable inputs do. Without `--spec` the field is not read, as now.
- `scripts/ticket-deps.py`, `main`: a rejected `hubFiles` prints one `ticket-deps.py: ` line to stderr, nothing to stdout, leaves the ticket file unchanged, and exits 1, as for an unreadable graph.
- Each script rejects only the field it reads. `scripts/run-pass.py` needs no change: it already hands off a lint that exits non-zero with its stderr line, and logs a failed `ticket-deps.py` as an `issue:`.

Text the change makes untrue:

- `scripts/ticket-lint.py` header: what exits 2, and the closing sentence on where `criticalPaths` comes from. The `read_critical_paths` docstring: the forms it reads, and that it rejects the rest.
- `scripts/ticket-deps.py` header: the `hubFiles` sentence and the exit 1 causes.

Tests:

- New cases go in `tests/acceptance/test_ticket_deps.py` and `tests/acceptance/test_ticket_lint_spec.py`. They include the forms the rejection must not reach: an empty quoted string still reading as the empty list, and a key line holding a value with blank and comment lines beneath it (indented and at column 0).
- Existing tests keep their assertions; the search of the unit and acceptance tests found none that depends on an unrecognized form being ignored.

**Out of scope:** reading multi-line flow lists, mappings, or block-form `symbols:` (they are rejected); `scripts/required-checks.py`; templates, migrations, and any state dir's REPO.md.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] With `hubFiles` written as a non-empty one-line list, holding quoted and unquoted entries and followed by a comment, `ticket-deps.py` adds no dependency for a shared file that the list names, whether the share comes from the other row's ticket Scope or from its PR's files. A shared file the list does not name still adds one. A test covers this and fails at the base.
- [ ] With `criticalPaths` written as a one-line list of paths, `ticket-lint.py --spec` reports the `critical-path` error for a ticket below `high` whose Scope names a listed file. A test covers this and fails at the base.
- [ ] A `hubFiles` block list is still read when its key line carries a comment containing brackets (such as `# [] when none`), and when a comment at column 0 sits above its entries: its files add no dependency. A test covers both and fails at the base. (respec 1)
- [ ] With `hubFiles` in a form Scope rejects, `ticket-deps.py` exits 1, prints nothing to stdout, leaves the ticket file's bytes unchanged although another open row shares a file with it, and its stderr names REPO.md, `hubFiles`, and the text found. A table test covers each rejected form that Scope lists (on the key line, under a key line holding each of the three value forms, in the block, and the repeated key), and fails at the base. (respec 2)
- [ ] With `criticalPaths` in a rejected form, `ticket-lint.py --spec` exits 2 with nothing on stdout, and its stderr names REPO.md, `criticalPaths`, and the text found, for a `standard` and for a `high` ticket, also when the ticket has a lint error of its own. A test covers a scalar, a mapping, and a multi-line list, and fails at the base. (respec 1)
- [ ] A rejected form in one field does not stop the script that reads only the other: with both fields rejected, each script's stderr names its own field and not the other. A test covers this and fails at the base. (respec 1)
- [ ] With `hubFiles` holding an entry that has a further `path:` line without its own dash, `ticket-deps.py` exits 1, prints nothing to stdout, leaves the ticket file unchanged, and its stderr names REPO.md, `hubFiles`, and that line. A row in the rejected-forms table covers this and fails at the base. (rework 1)
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-31

- Underspecified: Out of scope excluded an error for unrecognized list forms, against the PROJECT.md Decision that hand readers of REPO.md reject any form they do not know, so a mapping, scalar, or multi-line list would still have been read as no paths.
- Changed: Scope lists the accepted forms and rejects the rest, on the key line and in the block, and states each caller's output and exit code; criteria cover the rejection in both scripts.
- No branch exists, so no earlier work is affected.

## Re-spec 2 - 2026-12-31

- Underspecified: rejected forms covered only the key line and the block under a bare key, so entries under a key line that already held a value, a flush-left line, or a repeated key would still be dropped silently.
- Changed: Scope states where a field ends and rejects those three cases, and says a `- ` line is always an entry; criterion 4's table covers them.
- No branch exists, so no earlier work is affected.

## Rework 1 - 2026-12-31 (review)
Source: reports/ENG-327-review-8.md; passed tips: none; bounced tip: c878257c4689c0da9791507668193f1b3612b4d1

### Required fixes
- [ ] scripts/ticket-lint.py:321 - Reject a `path:` line inside an entry instead of ignoring it: add
  `elif text.startswith("path:"): reject(line)` just before the `[\w-]+:` other-key branch (a deeper
  `path:` in a `why:` continuation stays ignored, by the branch at line 311). Add the row
  `(entry + "    path: src/a.py\n", "path: src/a.py")` to the table in
  `test_a_rejected_hub_list_exits_1_and_leaves_the_ticket` (tests/acceptance/test_ticket_deps.py:187).
  It fails when the new branch is removed: the script then exits 0 and prints that ENG-9 depends on ENG-1,
  where with the branch it exits 1 with empty stdout. Record its mutation break.
  criterion: new: With `hubFiles` holding an entry that has a further `path:` line without its own dash, `ticket-deps.py` exits 1, prints nothing to stdout, leaves the ticket file unchanged, and its stderr names REPO.md, `hubFiles`, and that line. A row in the rejected-forms table covers this and fails at the base.
- [ ] scripts/ticket-lint.py:274 - (text) Replace the whole `read_critical_paths` docstring with:
  """[(path, [symbols])] from the REPO.md list `field`. Reads `[]`, an empty quoted string, a one-line
  list of paths, and the block form (`- path:` entries with optional one-line `symbols:`, or bare
  strings). Skips blank and comment lines, and an entry's other keys (`why:`) with their continuation
  lines. Raises ValueError, naming the file, field, and text, for a second key line of the field or
  any other value or line in it."""
