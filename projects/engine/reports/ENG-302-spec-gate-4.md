# ENG-302 spec-gate report 4

Read at `origin/main`. `ticket-lint` gave no errors. Its warnings are all `sibling-overlap`: one-line name
edits in `commands/manage.md`, `commands/upgrade.md`, `README.md`, `scripts/allow.py`, and
`test_allow_coverage.py` that every port ticket makes. Each ticket edits a different line, so they can run in
parallel and a rebase resolves them.

## Notes

- The three gaps in spec-gate-2 are closed by Re-spec 1:
  - `allow.py` replaces the nonexistent `allow.sh`.
  - `nothing to fold` now applies only when no project holds a knowledge file. The empty-file case lists the
    removed file under `changed:` with the `by hand:` block, which matches the code: `unlink` and
    `changed.append(src)` run for an empty body.
  - An empty-string argument is a model case and a port rule, as bash `${1:?}` treats it.
- Checked against the base:
  - The only callers are `commands/manage.md:184` and `commands/upgrade.md:58`.
  - `test_allow_coverage.py:153` holds the only test mention of the `.sh` call line.
  - `allow.py:59` and `modelcheck.BASE_NAMES` already list `fold-knowledge`.
  - The heredoc imports only `os`, `re`, and `sys`.
  - The `changed:` de-duplication, the sorted slugs, the skipped non-directory entries, and the
    case-insensitive section routing all match the ticket.
  - `tests/acceptance/models/` exists, and no `test_fold_knowledge*.py` exists.
- Risk `standard` is acceptable: the model pins the behavior first. The ticket adds no rule exceptions, so
  item 17 does not apply.
- Criterion 57 is a search over doc and prompt wording, which item 2 allows. It is marked review-checked.

## Verdict
verdict: READY
