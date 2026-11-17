# ENG-074: Note the prefix check's limit in the allow-coverage test

- **Type**: Docs
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 0 (a comment or docstring of a few lines in one test file; no business logic)
- **Depends on**: ENG-073
- **On merge**: none
- **Source**: BACKLOG.md item (docs) "tests/acceptance/test_allow_coverage.py prefix check only catches `timeout <one token> bash`..." (ENG-065 review); owner chose to note the limit in the test

## Context

`tests/acceptance/test_allow_coverage.py` flags a prompt call written with a prefix in front of the
interpreter, since an allow rule `Bash(bash <path> ...)` does not match `timeout 60 bash <path>`.
The detector (`PREFIX_BREAKER`, used by `collect_calls`) only recognizes `timeout <one token>`, `env`,
and a bare `VAR=token` assignment directly before the interpreter. A `timeout` with options or
anything other than a single duration token (`timeout -k 5 60 bash ...`) and an assignment whose value
contains whitespace (`FOO="a b" bash ...`) are not recognized and pass the check. No prompt makes such a call today, so
the gap is a known limit, not a live defect; the owner chose to record it in the test rather than
widen the pattern.

## Scope

- `tests/acceptance/test_allow_coverage.py`: add a comment or docstring at `PREFIX_BREAKER` (or at
  `test_flags_a_prefix_in_front_of_the_interpreter`) that says what the prefix check catches, names the
  two forms it misses (`timeout` with options or anything other than a single duration token, e.g.
  `timeout -k 5 60 bash`; an assignment whose value contains whitespace, e.g. `FOO="a b" bash`), and says a prompt must not use such a form because the allow rule would
  not match it. Follow the comment bar (common.md): state the limit once, briefly, with no ticket id or
  process history.
- The end state of the file is ENG-073's (its `EXEMPT` table and new test); this ticket adds only the
  note on top of that and touches no other line.

**Out of scope:** widening `PREFIX_BREAKER`; any change to `collect_calls`, `problems`, or test
behavior; `scripts/allow.sh`; `CHANGELOG.md` (a test comment changes nothing a plugin user sees).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 1) `tests/acceptance/test_allow_coverage.py` carries a comment or docstring at the prefix check stating that it recognizes only the narrow `timeout <one token>`, `env`, and plain-assignment forms, and that `timeout` with options or anything other than a single duration token (e.g. `timeout -k 5 60 bash`) and an assignment whose value contains whitespace (e.g. `FOO="a b" bash`) are not detected.
- [ ] The change is comment or docstring only: no executable line of the file changes, and the acceptance suite (`python3 -m unittest discover -s tests/acceptance`) passes with every assertion unchanged.
- [ ] The note contains no ticket id, owner-decision wording, or pointer into factory files.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-16

- The note's two undetected forms were worded loosely: a quoted assignment value without whitespace is caught, and `timeout 60 bash` has several words yet is caught.
- Scope, Context, and criterion 1 now say whitespace in the assignment value and "options or anything other than a single duration token" for `timeout`.
- No branch work exists yet.
