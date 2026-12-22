# ENG-298 spec-gate report 2

Read at `origin/main` after `git fetch`. The dependencies ENG-264, ENG-266 and ENG-268 are integrated.

## Lint
- `ticket-lint.py` errors: 2, both `test-parallel.py does not exist at origin/main`. Scope item 2 says
  the file is new ("a new file, absent at the base"), so they are not gaps.
- The `sibling-overlap` warnings (ENG-272, 277, 281, 287, 294, 297, 307) are all about `CLAUDE.md`, and ENG-297 also
  names `ci.yml`. ENG-298 edits one CLAUDE.md line (the `scripts/test-parallel.sh` run instruction at line
  11) and does not touch `ci.yml`. The other tickets do not touch that line, so the edits can merge in either
  order. Only a trivial textual conflict is possible.
- The two `review-only` warnings are on the doc criterion (CLAUDE.md wording, allowed) and on the criterion
  that the docstring is the old header with the name changed.

## Check results
1. Grounded scope: pass. `scripts/test-parallel.sh` exists at the base and its header and behavior match the
   ticket: getopts `:j:`, the `^[1-9][0-9]*$` check, `ls -S`, the `cf-test-parallel.XXXXXX` temp dir, and
   the exit codes 0/1/2. The `test-parallel` name is already in `modelcheck.BASE_NAMES`. The `ModelCase`
   `SCRIPTS_DIR` and `HISTORY_REPO` overrides exist, as the Unverified assumptions say.
2. Testable criteria: pass.
   - A search of the whole repo (excluding `migrations/`) for `test-parallel` finds only CLAUDE.md:11, the
     script itself, and `modelcheck.py:30`. No test depends on the script, so the "no existing test
     affected" claim holds.
   - `ci.yml` and the `test_*` modules that list `scripts/` (the migration tests) do not depend on this
     `.sh` by name.
3. Open questions: none.
4. Invariants: listed, with a reason for each.
5. Contracts: the model JSON keys match the `modelcheck.py` schema (`script`, `origin`, `kind`, `exits`).
6. Size: LOC 70, fine.
10. Risk `standard`: no criticalPaths symbol or strong-model trigger is changed.
11. Docs: only CLAUDE.md:11 goes stale, and it is in Scope.
13. Correct as written: what the ticket quotes from the `.sh` matches the code. A `-j` with no value goes to
    the `*` case, which prints the usage line and exits 2, and the ticket's input families cover it. The
    no-module case works as the ticket says ("recorded as observed").
17. No exception clause is added against a rule stated elsewhere.

## Notes
- The criterion on the docstring ("the old header with the name changed") is checked only by review. A model
  test could compare it to the archived `.sh` header, but it is documentation text and the lint warning is
  acceptable.
- Whether deleting `scripts/test-parallel.sh` changes the `ci.yml` `scripts/*.sh` lint glob is harmless:
  the glob still matches the other scripts.

## Verdict
verdict: READY
