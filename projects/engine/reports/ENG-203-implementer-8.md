# ENG-203 implementer report 8 (Rework 1)

Ticket ENG-203, branch eng-203-lint-sibling-overlap-path-matching, tip e5136e57be4a99b4e15a3a06d1ba5009856feacb, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-203-lint-sibling-overlap-path-matching. The checkout had no `origin/<branch>` ref, so there was no own-commit check.

## Files touched (this pass)
- scripts/ticket-lint.py: `scope_files` condition is now `if name and ("/" in tok or (stem and ext in FILE_EXTENSIONS)):`, so `deploy/Dockerfile` counts. The header `sibling-overlap` paragraph is replaced with the exact text from the fix.
- tests/acceptance/test_ticket_lint_siblings.py: `test_bare_real_file_name_still_warns` became the table `test_real_file_names_still_warn` with rows `README.md` and `deploy/Dockerfile`.

## Rework checklist
- [x] ticket-lint.py condition changed.
- [x] Header paragraph replaced verbatim.
- [x] Mutation record rebuilt at the new tip. The placeholder, glob and dot-only row breaks fail at the assertion (line 152 now, since the table test grew by 2 lines).

## Tests
- `python3 -m unittest discover -s tests/acceptance -p 'test_ticket_lint*.py'`: 47 tests, OK. This ran only the ticket-lint files. I did not run the full acceptance suite, which belongs to acceptance-test.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 113 tests, OK (skipped=36, discord.py absent).
- The tests pin these invariants:
  - Code names are not files.
  - A bare name and the same name with a directory count once, in both lint directions.
  - `./` is ignored.
  - Different directories do not match.
  - Real bare names and `dir/Name` tokens still warn.
  - Placeholder, glob and dot-only tokens do not count.
  - One warning per distinct file.
- Pre-existing tests edited: `test_ticket_lint_siblings.py:test_bare_real_file_name_still_warns` was replaced by the table version the Required fixes name. Its assertion is kept as a row.
- No acceptance spec was added; the edited spec is the file above. Single-file command: `python3 -m unittest discover -s tests/acceptance -p test_ticket_lint_siblings.py`. It passes at the tip (12 tests).

## Doc claims
- ticket-lint.py header, `sibling-overlap`: only file names count (a `/` token with a non-empty last segment, or a bare non-empty stem with a known extension, none with `<`, `>`, `*`, `$`). This matches `scope_files`. One file in several forms counts once, and different directories do not match. This matches `shared_files`. One report per pair per file matches `rep.overlaps` in `sibling_overlap`.

## Bug regression at base
- Base is origin/main at 0c5015fcf720e87c9ec12ba25d3100a6a13fc5b5. I copied the test file into the scratch `regress-ENG-203` and ran `python3 -m unittest discover -s tests/acceptance -p test_ticket_lint_siblings.py`: 12 tests, 10 failures.
- The failing assertions name the bug:
  - Line 118 fails for both `sys.path` and `0.3`, which pair the tickets.
  - Line 128 fails (0 != 1) in both directions for `allow.sh` and `scripts/allow.sh`.
  - Line 135 fails for `util.py` against `./util.py`.
  - Line 152 fails for all four placeholder, glob and dot-only rows.
- The `deploy/Dockerfile` row passes at base. It passes at base because the old condition did not have that defect. The previous tip had it, and the mutation "dockerfile dropped" reproduces it.

## Mutation checks
`mutation-items.sh` line: `at e5136e57be4a99b4e15a3a06d1ba5009856feacb f2b2fd876a869198`. A rerun at the final tip printed the same hash, so the table stands.

The checks ran in the `mutate-ENG-203` scratch (Python stdlib only, so no provisioning commands were needed). `tree-record.sh` of the task checkout before the scratch and after removing it gave the same output, a clean status and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.

| item | break (ticket-lint.py, `scope_files`/`shared_files`/`sibling_overlap`) | failing line |
|---|---|---|
| siblings.py:116 row `sys.path` | extension test replaced by `ext.isalpha()` | 118 |
| :116 row `0.3` | extension test `or ext.isdigit()` | 118 |
| :118 | same as the two rows above | 118 |
| :121 | tokens containing `src/` dropped | 121 |
| :126 row target one, :128 | drop bare-name clause a | 128 |
| :126 row target two, :128 | drop bare-name clause b | 128 |
| :129 | `max` replaced by `min` over directory count | 129 |
| :130 | warning text names `mine` twice | 130 |
| :131 | warning text names `mine` twice | 131 |
| :135 `util.py` / `./util.py` | no `./` strip and no bare clauses (this also fails line 137) | 135 |
| :137 `./a/util.py` / `a/util.py` | no `./` strip | 137 |
| :139 (rejected alternative) | compare by final segment alone | 139 |
| :143 row `README.md`, :146 | bare names dropped (`"/" in tok` only) | 146 |
| :143 row `deploy/Dockerfile`, :146 | previous condition `... and stem != ""` | 146 |
| :150 row `docs/<id>.md`, :152 | regex `[*$]` | 152 |
| :150 row `src/*.py`, :152 | regex `[<>$]` | 152 |
| :150 row `.git`, :152 | `ext == "git"` accepted | 152 |
| :150 row `.md`, :152 | drop the stem requirement | 152 |
| :158 (dedupe by file) | return `found` unfiltered | 158 |
| :158 (dedupe by pair) | `rep.overlaps` check replaced by `if True` | 158 |

The "no strip and no bare clauses" break also fails line 137 because `./a/util.py` stops matching `a/util.py`. Its own failing line, 135, comes first.

## Build, lint
- No codegen or build is set.
- `commands.lint`: I ran only the `py_compile` part (`python3 -m py_compile scripts/*.py tests/acceptance/*.py`), which passes. I did not run the `bash -n` or shellcheck parts, because I changed no shell script.
- `git diff --stat origin/main` lists only the two files above.

## Invariant check
Merging stays gated: the lint only warns, and no gate changed. `scope_paths` and its other callers are untouched.

## Unverified assumptions added
None.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: e5136e57be4a99b4e15a3a06d1ba5009856feacb
