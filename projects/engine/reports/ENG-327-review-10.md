# ENG-327 review report (Rework 1)

- Branch: `eng-327-inline-hubfiles-list`, two commits on `0199545`
- Tip reviewed: `02f5d4116404a484c346383338cf8d336e22674b`
- Scope of this review: the full diff (`git diff origin/main...HEAD`), since review bounced the last tip,
  with the change since `c878257` read line by line.

## Blocking findings

None.

## Required fixes from ENG-327-review-8

1. `path:` line inside an entry: **fixed**. `scripts/ticket-lint.py:322` rejects it before the other-key
   branch. Probed after a bare entry, after `why:`, and after `symbols:`; each raises with the line named.
   `path:` text deeper than a `why:` is still continuation, and a commented-out `# path:` is still skipped.
   The table row is at `tests/acceptance/test_ticket_deps.py:187`.
2. Docstring: **fixed**, word for word, and true of the code.

The change since `c878257` holds only these two fixes and the table row.

## Acceptance criteria

Judged by reading the tests and the implementer's recorded runs; review ran no acceptance tests.

1. One-line `hubFiles`, Scope and PR: **pass**. `test_ticket_deps.py:104`: bare, double-quoted, and
   single-quoted entries with a trailing comment, one share from a PR, and an unlisted file that still adds
   `ENG-4`. Base failure recorded at line 112.
2. One-line `criticalPaths`: **pass**. `test_ticket_lint_spec.py:59`. Base failure recorded at line 62.
3. Block list past a bracketed key comment and a column-0 comment: **pass**. `test_ticket_deps.py:114`.
   Both subtests recorded failing at the base.
4. Rejected `hubFiles` forms: **pass**. The table at `test_ticket_deps.py:153` has a row for each form Scope
   lists, and checks exit code, stdout, message, and ticket bytes.
5. Rejected `criticalPaths`: **pass**. `test_ticket_lint_spec.py:66`: scalar, mapping, and multi-line list,
   each at `standard`, `high`, and an invalid Risk (the ticket's own lint error).
6. Each script rejects only its own field: **pass**. `test_ticket_deps.py:202`.
7. Further `path:` line in an entry (rework 1): **pass**. Row at `test_ticket_deps.py:187`. Recorded failing
   at the base at line 197 with exit 0, and as the only failing subtest when the new branch is removed.
8. No invariant regressions: **pass**, below.

Bug record: the base failures are recorded in ENG-327-implementer-7.md and, for the new row,
ENG-327-implementer-9.md, on the assertions that name the bug. The fix is in `read_critical_paths`, the
cause the Context names.

## Invariants

- Merging stays gated: holds. No PR call is added. A rejected `criticalPaths` stops the lint with exit 2,
  and `run-pass.py` `stage1` hands off any non-zero lint using its stderr line when stdout is empty.
- State upgrades are never skipped: not touched. No REPO.md field, template, or state format changes.
- Rules agree across agents: not touched. No prompt changes, and no statement about these fields in
  `agents/`, `commands/`, `pipelines/`, or `references/` contradicts the new behavior.

## Mutation record

`mutation-items.py check` over `origin/main` with both implementer reports: exit 0, nothing printed. No
`--skip-hash`, since no acceptance-test report exists. I read the claim rows against the tests; the re-run
rows match the lines the new row shifted, and the rows left in report 7 cover tests that did not change.
No mutation was run.

Pre-existing tests: no assertion, row, or case changed. Only the helpers `run_deps` and `lint` were edited.

## Linter

`commands.lint` run in the scratch: passed. `shellcheck` is not installed here (REPO.md Tooling gaps); no
shell file changed.

## Bot reconciliation

`REPO.md` has no `reviewBot` block; section skipped.

## Non-blocking notes

- `scripts/ticket-lint.py:298`: a field ends only at a `\w+:` line, as Scope defines it, so a hyphenated
  top-level key (`other-key: x`) right after a block list is rejected with that line named. REPO.md has no
  such key today, and the failure is loud.
- A second `symbols:` line in one entry replaces the first. It only changes symbol names in a warning.
- With an explicit `--repo-md` and a directory holding no ticket to lint, a rejected list is not reported.
  Nothing is linted in that case.

## Coverage

- Reviewed all four changed files, plus the call sites of both scripts in `scripts/run-pass.py`, and
  `scripts/required-checks.py` as the sibling reader (same `unreadable value:` message shape).
- Probed `read_critical_paths` with 27 lists, most of them around the new branch, plus quotes, globs,
  comments, tabs, and CRLF. This repo's `REPO.md` reads as two `hubFiles` and four `criticalPaths` entries;
  `templates/REPO.md` reads as empty lists.
- `origin/main` has moved two commits past the base. They touch none of the four files, and a trial merge
  is clean.
- `REPO.md` Review checklist: applied Every diff and Scripts. The other sections' paths are untouched.
- UI inspection does not apply: `commands.preview` is empty and no UI changed.
- There is no `REVIEW.md` at the repo root, and no design doc (Milestone `none`).

## Verdict
verdict: APPROVE
tip: 02f5d4116404a484c346383338cf8d336e22674b
