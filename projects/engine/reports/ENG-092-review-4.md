# ENG-092 review 4

Verdict: APPROVE (tip 4761769, base origin/main)

## Blocking findings
None.

## Acceptance criteria
1. Default-limit tests pass with the vars exported, fail at base: pass. `fixture.py:39-41` pops every `REMOVED_VARS` name before `Scratch.env` is updated. The implementer records `test_push.test_default_timeout_is_30_seconds` failing at base and passing with FETCH=7 and PUSH=9 exported (test_push and test_checkout runs).
2. Test asserts neither var is in `Scratch.env`: pass. `test_fixture.py:41-47` sets each var in `os.environ`, builds a `Scratch`, and asserts `assertNotIn`. The implementer's mutation record shows removing either name from `REMOVED_VARS` fails it (subTest per var). The var is absent from the base env, so the assertion can fail only through the fixture.
3. Per-call env still reaches the script: pass. `Scratch.run` merges the per-call env after the base env is built; the diff leaves it untouched, and the implementer ran test_checkout (168) and test_push with the vars exported.
4. Pre-existing tests keep assertions: pass. The diff only adds a test; no existing test is edited.
5. CHANGELOG `## Unreleased` bullet: pass. The text matches the fixture change.
6. No INVARIANTS regressions: ticket lists none; the diff is test-only.

Chore check: no script, migration, or shipped behavior change; no pre-existing assertion changed.

## Lint
Ran bash -n over scripts and migrations, py_compile, and shellcheck -S warning: all clean.

## Bot
REPO.md has no reviewBot block; skipped.

## Conventions
The new test sits beside `test_parent_factory_vars_do_not_leak` (test_fixture.py:31) and uses the same mock.patch.dict and addCleanup pattern. The subTest loop is a single test, not copied blocks.

## Non-blocking notes
- The two timeout vars could instead join the `LEAKED` dict so the existing test covers them. The separate test is acceptable.

## Coverage
Reviewed CHANGELOG.md, tests/acceptance/fixture.py, tests/acceptance/test_fixture.py, and the implementer report. I ran no acceptance tests (the implementer's run and mutation record was judged). No UI.
