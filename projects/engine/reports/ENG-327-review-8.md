# ENG-327 review report

- Branch: `eng-327-inline-hubfiles-list`, one commit on `origin/main`
- Tip reviewed: `c878257c4689c0da9791507668193f1b3612b4d1`
- First review, full diff (`git diff origin/main...HEAD`)

## Blocking findings

1. `scripts/ticket-lint.py:321` - correctness - A `path:` line inside an entry (its dash forgotten) is
   taken for an ignored other key, so that path is dropped without a word. Scope reads `path:` and
   `symbols:`, ignores only an entry's *other* keys (`why:`), and says everything else is "rejected,
   never skipped or partly read". Reproduced through the real script with this owner-written REPO.md:

   ```
   criticalPaths:
     - path: scripts/lock.py
       why: leases
       path: scripts/ticket-deps.py
       why: deps
   ```

   `ticket-lint.py --spec` on a `standard` ticket whose Scope names `scripts/ticket-deps.py` exits 0 with
   no output. With the dash in place it exits 1 with the `critical-path` error. For `hubFiles`,
   `read_critical_paths` drops the second path the same way, so `ticket-deps.py` would add the dependency
   the owner listed the file to avoid. Direction: reject a `path:` line before the other-key branch, and
   add a row to the rejected table.
2. `scripts/ticket-lint.py:274` - contract - `(text)` - The docstring says `ValueError` is raised for "any
   other value or line in it", after listing only `- path:`, `symbols:`, and bare strings. The code skips
   blank lines, comment lines, and an entry's `why:` with its continuation (lines 298, 311, 321), and
   real `criticalPaths` entries carry `why:`. Facts the replacement keeps: the return shape, the four
   forms read, `symbols:` being optional and one-line, `ValueError` naming file, field, and text, and its
   two causes. The replacement text is under Required fixes.

## Acceptance criteria

1. One-line `hubFiles`, Scope and PR: **pass**. `test_ticket_deps.py:104` has bare, double-quoted, and
   single-quoted entries with a trailing comment, one share from a PR, and an unlisted file that still
   adds `ENG-4`. Base failure recorded at line 112.
2. One-line `criticalPaths`: **pass**. `test_ticket_lint_spec.py:59`; base failure recorded at line 62.
3. Block list past a bracketed key comment and a column-0 comment: **pass**. `test_ticket_deps.py:114`;
   both subtests recorded failing at the base.
4. Rejected `hubFiles` forms: **pass**. The table at `test_ticket_deps.py:153` has a row for each form
   Scope names, and checks exit code, stdout, message, and ticket bytes. Finding 1 is a form Scope's
   general rule covers but its list does not name.
5. Rejected `criticalPaths`: **pass**. `test_ticket_lint_spec.py:66` covers scalar, mapping, and
   multi-line list, each at `standard`, `high`, and an invalid Risk (the ticket's own lint error).
6. Each script rejects only its own field: **pass**. `test_ticket_deps.py:201`.
7. No invariant regressions: **pass**, below.

Bug record: the implementer's report records the new tests failing at base `0199545` on the assertions
that name the bug. The fix is in `read_critical_paths`, the cause the Context names.

## Invariants

- Merging stays gated: holds. No PR call is added. A rejected list now stops the lint instead of
  letting a critical file pass unlisted; finding 1 is the remaining silent case.
- State upgrades are never skipped: holds. No REPO.md field or template changes. `templates/REPO.md`
  and this repo's own `REPO.md` both read correctly with the new parser.
- Rules agree across agents: no prompt changes. No statement in `agents/`, `commands/`, `pipelines/`, or
  `references/` found that the new exits contradict.

## Mutation record

`mutation-items.py check` over `origin/main` with the implementer report: exit 0, nothing printed. The
claim rows were read against the tests; each failing line is an assertion for its claim, or the exit-code
check in `run_deps` for rows about a form not being rejected. No mutation was run.

## Linter

`commands.lint` run in the scratch: passed. `shellcheck` is not installed here (REPO.md Tooling gaps); no
shell file changed.

## Bot reconciliation

`REPO.md` has no `reviewBot` block; section skipped.

## Non-blocking notes

- `scripts/ticket-lint.py:319`: a second `symbols:` line in one entry replaces the first. It only changes
  the symbol names in a warning.
- `scripts/ticket-lint.py:694`: with an explicit `--repo-md` and a directory holding no ticket to lint, a
  rejected list is not reported and the exit is 0. Nothing is linted in that case.
- An unquoted brace glob in a one-line list (`[src/{a}.py]`) is rejected with the clear error; quoted, it
  is accepted. This seems right, since a bare brace is not plain text in a YAML flow list.
- The implementer's disclosed choices (a comment needs whitespace before `#` in the block form too,
  matching quotes, brackets inside `symbols:` rejected) fit Scope.

## Coverage

- Reviewed all four changed files, plus `scripts/required-checks.py`, the `ticket-lint.py` and
  `ticket-deps.py` call sites in `scripts/run-pass.py`, `scripts/rework.py`, and the prompts that call
  either script.
- Probed `read_critical_paths` with about 45 lists (comments, quotes, globs, nesting, indentation,
  front-matter edges), and ran `ticket-lint.py --spec` on the finding 1 case.
- `REPO.md` Review checklist: applied Every diff and Scripts. The other sections' paths are untouched.
- No acceptance tests were run, per the gate's rules. UI inspection does not apply: `commands.preview`
  is empty and no UI changed.
- There is no `REVIEW.md` at the repo root. The ticket's milestone is `none`, so there is no design doc.

## Required fixes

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

## Verdict
verdict: REQUEST_CHANGES
tip: c878257c4689c0da9791507668193f1b3612b4d1
text-only: no
