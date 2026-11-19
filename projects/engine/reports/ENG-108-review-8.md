# ENG-108 review 8

- Verdict: **APPROVE**
- Branch: eng-108-checks-evidence-always-waits, tip 4c9ddd0fcb5a44cb5d8b5b6efad85d412033a368, base origin/main (5a7c99b)
- Mode: full review (first review of this branch)
- Scratch: worktrees/review-eng-108-checks-evidence-always-waits (removed after this report)

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

1. No GREEN at current head runs `ci-wait.sh` and exits with its result: **pass**. The exit-3 branch is gone, so `checks-evidence.sh:47` (`timeout "$bound" bash .../ci-wait.sh`) is reached on every path that does not exit earlier. In `test_decisions`, the rows "6 no logged GREEN, checks pass" (0) and "checks fail with their own code" (8) assert `pr checks` is called and the exit code passes through. The implementer's base run (fifth argument `false`) fails at `assertEqual(done.returncode, code)` with `3 != 0` and the "babysit is false" line. That assertion names the bug, so the Bug regression record is complete.
2. A GREEN qualifies only at a current head equal to the recorded head. Stale, other SHA, other PR (13/123), prefix, extension, and no-recorded-head cases fall through: **pass**. Each of those rows pairs the GREEN with failing checks (expect 1, `pr checks` called), so a looser GREEN check turns the exit into 0. Mutations M1-M7 in the implementer report each fail a named row. The mutation M1 (drop the head==recorded check) is caught by the "nothing recorded" row, not row 1. That is correct, because row 1's GREEN is at the old head.
3. One line, and the `qualified at <head>` pin is unchanged: **pass**. Every row calls `assert_pin` and asserts one line. The output lines in the script are unchanged.
4. The old shape (5 args ending true/false, 6 args) and a missing argument exit 2 with `usage:` and make no gh call: **pass**. These are the usage rows "old shape, babysit true/false", "old shape with a bound", and "missing project dir". With five arguments the fifth is parsed as the bound and fails `^[1-9][0-9]*$`. Six arguments fail the `$# -eq 4 || $# -eq 5` check.
5. The header lists arguments and exits 0/1/2/124, with no `babysit` argument and no exit 3, and keeps the GREEN log line: **pass**. Header test asserts both presence and absence (M16, M17).
6. No doc says `babysit: false` stops Auto-merge's checks from watching CI or names a decline class for it: **pass**. I grepped `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, `templates/`, `README.md`, and `scripts/` for `no-green`, "watches no CI", "entirely to humans", "never watches CI", "until a human", and every `babysit` false statement. Only the reworded lines remain (manage.md:1056, 1448-1451; init.md:77-79; guide.md:240; templates/REPO.md:61-62).
7. `merge.sh decline ... no-green` exits 2 with `unknown class` on stderr and empty stdout. The test row fails at the base: **pass**. See the `test_unknown_class_is_a_usage_error` table. The base run is recorded as `0 != 2`. "Every other class keeps being accepted": the diff keeps the other 7 in `CLASSES` (merge.sh:34), and the header list matches manage.md's decline list. See note 1 on how far the existing tests cover this.
8. Pending at the bound: exit 124 and no leftover process: **pass**. `test_7` keeps its 124, `pr checks`, "pending", pin, and `elapsed < 15` assertions under the new argument list. M10 and M11 are recorded.
9. Pre-existing tests of other behavior keep their assertions: **pass**. Under the ticket's tests/acceptance Scope bullet, only argument lists and the expected values of former exit-3 rows changed. The old row 4 ("another SHA, babysit false") merged into row 3. The pin, one-line, `pr view`, test_7, and test_8 assertions are unchanged.
10. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Merging stays gated: **holds**. `checks-evidence.sh` still only reads (`gh pr view`, `ci-wait.sh`). The diff adds no `gh pr create/ready/merge` call, and merging still goes through `merge.sh run` under Auto-merge.
- Rules agree across agents: **holds**. The step 3 call line now matches the script's usage. The decline class list in manage.md (1411-1422) matches merge.sh `CLASSES` and its header. The babysit intro agrees with the drive (952) and Batch gate (1263, 1271), which start babysitting only when `babysit` is true. The open-PR pass still says "Launch no babysitter". No other caller of `checks-evidence.sh` exists (I grepped scripts/, bot/, commands/, agents/, and pipelines/). `allow.sh` uses the rule `checks-evidence.sh *`, which is unaffected.
- State upgrades are never skipped: **holds**. `templates/REPO.md` changes only a comment, not a field. No state format or layout changed.

## Spec checklist

- Key surfaces: no field, schema, or verdict name changed. Pass.
- Scope / out of scope: `babysit`'s meaning for the babysitter, the bound, and `ci-wait.sh` are unchanged. Pass.
- No invented constants: pass. Naming: pass.
- Engine invariants (rule agreement, migration, gh calls, `${CLAUDE_PLUGIN_ROOT}`): pass. The manage.md call keeps the `${CLAUDE_PLUGIN_ROOT}` form.

## Lint

`commands.lint` (bash -n, py_compile, shellcheck -S warning) ran at the tip: exit 0, no output.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Conventions

- The test changes keep the existing table style. `test_decisions` stays one table, and the usage rows and the merge.sh class rows use `subTest` tables, matching `tests/acceptance/test_lock.py` and the existing `test_merge.py` decline tests.
- The added test comment (test_checks_evidence.py, top of `test_decisions`) states why the rows pair GREEN with failing checks. It is a hidden constraint and passes the comment bar. It is accurate.
- The commit message and diff contain no ticket ids, Q numbers, or issue numbers.

## Doc claims checked

- checks-evidence.sh header: "Otherwise ci-wait.sh runs under the bound." True: line 47 is the only remaining path.
- manage.md:1054-1056: true per the script.
- manage.md:1448-1451: the babysit intro is true. Babysitting starts only under `babysit` true (952, 1263, 1271), and step 3 always calls the script with `requireChecks` true.
- init.md:77-79, templates/REPO.md:61-62, guide.md:240: true. The REPO.md wording is the ticket's On merge text.
- CHANGELOG `## Unreleased` entry: I reread it against the whole branch diff. Each clause matches: the usage string, no exit 3, old shape exits 2, `no-green` removed from both files with exit 2, and the four docs named.

## Correctness

- Argument parsing: 4 or 5 arguments. An old-shape `true`/`false` lands in `bound` and fails the numeric check, so there is no silent default of 300 for an old caller. Six arguments fail on the count. Neither shape reaches gh.
- No new destructive step, lock, or background process. The `timeout` process-group kill is unchanged from the base.
- Old run logs that hold a `no-green` decline line: merge.sh still reads the class text from the log. That class now differs from any valid class, so the repeat rule logs one new decline line for such a PR. This is harmless and matches "a class that differs counts as different".

## Non-blocking notes

1. The ticket's AC7 says every other class is "covered by the existing decline tests". `MergeDeclineTest` exercises only `risk`, `stack`, `checks-failed`, and `gate`. Wrongly dropping `stale-body`, `no-head`, `checks-pending`, or `merge-failed` from `CLASSES` would pass the suite. I confirmed by reading that the diff keeps all seven. A table row per class in `test_merge.py` would close the gap; this is a candidate BACKLOG item, not this ticket's defect.
2. init.md:77 calls the babysitter's job "fix red runs". The babysitter reruns flakes, pushes mechanical fixes, or escalates. That is close enough and not contradicted by the code.

## UI inspection

Not run: the diff has no browser UI, and `commands.preview` is empty.

## Coverage

- Reviewed: scripts/checks-evidence.sh (whole file), scripts/merge.sh (header, CLASSES, decline parse), commands/manage.md (open-PR pass 1025-1090, Auto-merge 1329-1430, babysit mode 1446-1480, and every `babysit` mention), commands/init.md, templates/REPO.md, docs/guide.md, tests/acceptance/test_checks_evidence.py (whole file), tests/acceptance/test_merge.py (decline tests), CHANGELOG.md.
- Not run, per my role: the acceptance tests. I judged them by reading the tests and the implementer's run, base-regression, and mutation records (implementer report 7).
- REPO.md Review checklist: I applied Every diff, Engine prompts, Scripts, and Shared code. Bot and Hook were not touched.
