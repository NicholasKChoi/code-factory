# ENG-203 review 9 (full review after Rework 1)

Branch eng-203-lint-sibling-overlap-path-matching, tip e5136e57be4a99b4e15a3a06d1ba5009856feacb, base origin/main (0c5015f; ENG-200 integrated, so the task is not stacked). I reviewed the scratch `review-eng-203-lint-sibling-overlap-path-matching` and diffed `git diff origin/main...HEAD`. The diff touches `scripts/ticket-lint.py` and `tests/acceptance/test_ticket_lint_siblings.py`.

## Blocking findings

None.

## Rework 1 Required fixes

1. `scripts/ticket-lint.py:186`: landed. The condition is now `if name and ("/" in tok or (stem and ext in FILE_EXTENSIONS)):`. `test_real_file_names_still_warn` (lines 141-146) is a table with the rows `README.md` and `deploy/Dockerfile`, and each row asserts `len(out) == 1`.
2. `scripts/ticket-lint.py:45-52` (text): landed. The paragraph matches the required text exactly, and every listed fact is still there.
3. Mutation record: landed. The four placeholder, glob, and dot-only rows now cite the assertion at line 152. The table grew by two lines, so the old line 150 assertion is now line 152, and line 150 is the `subTest` row line.

## Acceptance criteria

1. Code-name tokens (`sys.path`, `0.3`) give no warning, and a real path gives one. The regression test fails at the base. **pass**: lines 114-121. The implementer's base run fails at 118 for both rows.
2. `allow.sh` and `scripts/allow.sh` give exactly one warning in both directions, naming the pair and the file. **pass**: lines 123-131. The base warns nothing, and the record shows a failure at 128.
3. (respec 1) `util.py` and `./util.py` count as one file, and `a/util.py` and `b/util.py` do not pair. One mutation compares by final segment alone. **pass**: lines 133-139. The final-segment break fails at 139.
4. A bare `README.md` still warns. **pass**: line 146, row `README.md`. The `deploy/Dockerfile` row also covers a path with a directory and no extension.
5. Placeholder, glob, and dot-only tokens produce no warning. **pass**: rows `docs/<id>.md`, `src/*.py`, `.git`, and `.md` at line 152. Each row has its own break.
6. Two forms of one file plus another file give one warning per distinct file. **pass**: line 158 asserts 2 warnings over a run that lints both tickets. The breaks "unfiltered `found`" and "no `rep.overlaps` dedupe" both fail there.
7. The `--spec`, `criticalPaths`, and invariants checks see the same tokens as before. **pass**: `scope_paths` (lines 137-151) is unchanged. Its other callers (lines 354 and 458) still call it directly, and only `sibling_overlap` uses `scope_files`. No base test assertion was edited, because the diff only appends to the test file.
8. The header's `sibling-overlap` paragraph matches the new matching. **pass**: I read it against the code.
   - "A token with a `/` and a non-empty last segment, or a bare name with a non-empty stem ending in a known file extension" is the condition at line 186.
   - The `<`, `>`, `*`, `$` exclusion is the regex at line 181.
   - "Counts once" and "different directories do not match" are what `shared_files` does at lines 191-197.
   - "Once per pair per shared file per run" is `rep.overlaps`.
9. No INVARIANTS.md regressions. **pass**: see below.

Type is Bug. The implementer-8 record runs the new test file against the base `scripts/ticket-lint.py`: 10 failures, at 118, 128, 135, and 152, which are the bug's own assertions. The fix lands at the cause the Context names, `sibling_overlap` comparing raw `scope_paths` strings.

## Invariants touched

- Merging stays gated (`scripts/**`): **holds**. The diff adds no gh call, and the rule only warns.
- Rules agree across agents: the diff touches no file under agents, commands, pipelines, or references. `agents/ticket.md` only says the lint warns on a shared file, which still agrees.

## Mutation record

- `mutation-items.sh <scratch> origin/main` prints `at e5136e57be4a99b4e15a3a06d1ba5009856feacb f2b2fd876a869198`. This equals the hash in implementer-8's Mutation checks. No acceptance-test report exists for this ticket.
- I checked the rows one by one. Every row and assertion item has a row whose failing line is its own assertion: 118, 121, 128, 129, 130/131, 135, 137, 139, 146, 152, and 158.
- The break "warning text names `mine` twice" fails 131 when linting T-001 and 130 when linting T-002. Both are subTest rows of the same loop, so 130 and 131 each have a failing break.

## Linter

`commands.lint` exits 0, with shellcheck present. The diff changes no shell file.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no browser UI.

## Non-blocking notes

- `scripts/ticket-lint.py:196`: suppose one Scope names `a/util.py` and `b/util.py`, and the other names a bare `util.py`. The run then prints two warnings for that pair, one per directory form. The bare name is ambiguous, so the ticket's rule allows this, but it is one name on the sibling's side.
- `scripts/ticket-lint.py:197` (carried over from review 7): `README.md` and `docs/README.md` on one side against a bare `README.md` on the other reports only `docs/README.md`.
- `origin/main`-style ref tokens count as files under the ticket's rule (carried over from review 7). Reducing that noise is follow-up material, not part of this ticket.
- Line 196 is about 130 columns, longer than the file's usual width. This is cosmetic.

## Coverage

- I reviewed the whole diff of both files. I also read, in context, `scope_paths`, `depends_on`, `reaches`, `sibling_overlap`, and the other `scope_paths` callers.
- I read the ticket, review-7, implementer-8, REPO.md, LESSONS.md, INVARIANTS.md, spec-checklist.md, and the style sources (CLAUDE.md, references/common.md).
- `commands/upgrade.md` does not apply, because nothing changes a migration or state format. Milestone is `none`, so there is no design doc.
- The REPO.md Review checklist sections that apply are Every diff and Scripts. The diff changes no REPO.md field or state format, adds no destructive step, and adds no git command.
- I ran no tests and no mutations.

## Verdict
verdict: APPROVE
tip: e5136e57be4a99b4e15a3a06d1ba5009856feacb
