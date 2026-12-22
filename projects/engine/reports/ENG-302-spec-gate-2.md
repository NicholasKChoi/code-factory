# ENG-302 spec-gate report 2

Read at `origin/main`. `ticket-lint` gave one error (`scripts/allow.sh` does not exist) and many
`sibling-overlap` warnings. The warnings are the one-line name edits in `commands/manage.md`,
`commands/upgrade.md`, `README.md`, and `test_allow_coverage.py` that every port ticket makes. Each ticket
edits a different line, so they can run in parallel and a rebase resolves them.

## Notes

- Checked against the base and correct as written:
  - `fold-knowledge.sh` is a bash wrapper around a Python heredoc.
  - Callers are only `commands/manage.md:184` and `commands/upgrade.md:58`.
  - `test_allow_coverage.py:153` holds the synthetic `.sh` call line.
  - `allow.py` always emits the `.py` rule for `fold-knowledge`. It emits the `.sh` rule only while the file exists, so the coverage test goes red once the `.sh` is deleted unless the call line changes, as Scope says.
  - `modelcheck.BASE_NAMES` already lists `fold-knowledge`.
  - The `changed:` de-duplication, the sorted slugs, the skipped non-directory entries, and the case-insensitive heading match all match the code.
- The `-I` flag drops out of the port. The script imports only `os`, `re`, and `sys`, so this is fine.
- Risk `standard` is acceptable. The script moves user knowledge files, but the model pins it first.

## Spec gaps

- Scope item 3 "Other mentions" - names `scripts/allow.sh`, which does not exist at the base (lint error). The emitter is `scripts/allow.py`, and the `BASE` table in it needs no edit. An implementer would hunt for a missing file. Fix: in Scope item 3 replace `scripts/allow.sh` with `scripts/allow.py`, and keep the statement that the table needs no edit. [mechanical]
- Scope item 1 model cases, "nothing to fold" bullet - says a `projects/` with only empty knowledge files prints `nothing to fold`. The code does not do that. A zero-byte or headings-only file that exists is unlinked and added to `changed`, so the run prints `changed: projects/<slug>/<file>` and the `by hand:` block. This contradicts the next bullet and criterion 4, so a model written to the bullet fails on the live `.sh`. Fix: change the bullet so `nothing to fold` applies only when no project has any knowledge file (`INVARIANTS.md`, `spec-checklist.md`, `LESSONS.md`, `CONTEXT.md`). Move the "only empty ones" clause into the `empty` bullet, which already says the removed file is listed. [mechanical]
- Scope item 1 first case - the bash `${1:?...}` form also rejects an empty-string argument (exit 1 with the usage). Neither the model cases nor Scope item 2 name it, so a Python port that only tests `len(argv) < 2` would silently change the behavior. Fix: add a model case or input for an empty-string argument (exit 1, stderr usage with `{script}`), and make Scope item 2 say the port treats an empty argument as missing. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 3 owner=0 mechanical=3
