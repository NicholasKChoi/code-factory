# ENG-203 spec-gate report 2

ticket-lint with --graph and --spec at origin/main: no errors and no warnings besides sibling-overlap noise.

Checked and fine:
- `sibling_overlap` and `scope_paths` exist in `scripts/ticket-lint.py`. `rep.overlaps` is keyed by (pair, file), which supports the once-per-pair rule.
- `tests/acceptance/test_ticket_lint_siblings.py` exists and uses only `src/util.py`.
- `agents/ticket.md` line 25 only says the lint warns, so no doc states the matching. The header docstring is the only doc to change.
- Other tests that name sibling-overlap: none outside the siblings test file.
- The hub-file open question is edge behavior and is stated as out of scope, so it does not block.
- Risk standard, no Unverified assumptions, no On merge, and no rule exceptions are consistent with the ticket.

## Notes
- The same-file rule is not transitive when three forms exist (`allow.sh`, `a/allow.sh`, `b/allow.sh`). The implementer picks something reasonable, and an edge case is acceptable.

## Spec gaps
- Acceptance criteria 3 - the example `x` and `./x` has no extension, so Scope's own file-name filter drops a bare `x`, and the test would show no pairing while the criterion says one file. An implementer would guess whether extension-less names count - rewrite the criterion's example to a real file name, `util.py` and `./util.py` counting as one file, and make `./` forms of a name with an extension the case under test. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
