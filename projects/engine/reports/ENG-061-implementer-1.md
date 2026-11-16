# ENG-061 implementer report 1

Status: needs_review
Branch: eng-061-checks-evidence-qualified-at-test (base origin/main ba7f9db), tip 7286848b3f9b8f4072ae1f6145c7fba85083595a
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-061-checks-evidence-qualified-at-test

## Files
- tests/acceptance/test_checks_evidence.py: new `assert_pin` helper on `ChecksEvidenceCase`; called in `test_decisions` (every case; qualified iff exit 0) and `test_7` (exit 124, not qualified). `import re` added.

## Tests
`python3 -m unittest discover -s tests/acceptance -p test_checks_evidence.py`: 7 run, 7 pass. Full acceptance suite and `commands.unit` were not run.
Invariant: exit-0 line matches `#<pr>: qualified at (\S+)` anchored at line start with capture equal to the head; exit 1/3/124 lines do not match and contain `not qualified at <head>`.
Pre-existing tests edited: none; assertions kept, only added.

## Mutation checks (scripts/checks-evidence.sh, each reverted with git checkout)
- line 45 `qualified at x$head`: test_decisions case 2 failed on capture `x aaa… != aaa…`.
- line 58 `qualified: $head`: case 6 failed on `assertIsNotNone` (no match).
- line 51 dropped `not`: cases 1 and 4 failed on `assertIsNone` (anchored match found).
- line 59 dropped `not` (exit 124): test_7 failed on `assertIsNone`.
- Exit 1 `ci-wait.sh` failure line (line 60) is covered by case 3 but was not mutated separately.

## Doc claims
- helper docstring: "The pin is the capture of `^#<pr>: qualified at (\S+)`; a declined line must not match it and must read `not qualified at <head>`." True via `re.match` on `#{pr}: qualified at (\S+)` (match anchors at start) and the `assertIn`.

## Checks
- Lint: only `py_compile` on the changed file was run (passes); full `commands.lint` not run. No codegen or build configured.
- Diff touches only the test file; script and manage.md unchanged.
- Bug-ticket regression steps do not apply (Chore).
- Unverified assumptions added: none.
- Out-of-scope findings: none.
