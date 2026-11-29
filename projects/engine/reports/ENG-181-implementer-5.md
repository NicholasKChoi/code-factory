# ENG-181 implementer report

- Ticket: ENG-181 (Bug, risk high), `autoMerge.requiredChecks`: a configured check that never ran does not qualify a head
- Branch: `eng-181-requirechecks-unrun-workflow`
- Tip: `8553e3920400f11b0b86546c714dba4264de9e5a`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-181-requirechecks-unrun-workflow`
- Base: `origin/main` at `8c7cd80c9e06a8b8e306e5e1000579d33268bd50`

## What this run did

I resumed on the earlier run's commit (1d30204, now 326dea6 after the rebase). It covered all of Scope; I checked it against every Scope bullet and criterion. On top of it:

1. **Doc fix (manage.md).** The drive-pass babysit wait's exit-124 sentence now also names a required check still absent at the bound.
2. **New usage row.** `test_ci_wait.py` UsageTest had a "one positional" row that no single break could fail: it is guarded by both the arity check and `-n $pr`. I replaced it with an "empty pr" row, which only `-n $pr` guards.
3. **Migration test fix.** In `test_required_checks_migration.py` `test_existing_value_is_kept`, the bare-key row used to write `requiredChecks: ` with a trailing space, so it never exercised the bare-key form; the mutation check caught this. The row now writes `requiredChecks:` with nothing after the colon.
4. **Row isolation.** `test_checks_evidence.py` `test_malformed_required_checks_exit_5_before_any_gh_call` now clears the gh call log for each row. Before, row 2's no-call assertion could fail on row 1's leftover calls.
5. **Rebase.** The base moved to 8c7cd80 ("Restart babysitting on each PR a Rebases push moves"), which conflicted with the branch in `docs/guide.md`. I rebased onto it and kept both script additions in the `PR` row (`babysit-start.sh` and `required-checks.sh`).
   - 8c7cd80 adds no migration, so 013 is still the next number.
   - Its new manage.md prose starts each wait with "the same call Mode `babysit` uses", so it inherits `--factory`. `babysit-start.sh` makes no `ci-wait.sh` call.
6. **Header fix (ci-wait.sh).** The exit-1 line now says the watch's own exit 1 also passes through.

## Files touched (against base)

- `scripts/required-checks.sh` (new): the one parser of `autoMerge.requiredChecks`. Prints names; exit 0, 2 usage, 5 config.
- `scripts/ci-wait.sh`: required `--factory`, optional `--bound`, required-name polling over `gh pr checks --json name,workflow,bucket`, config exit 5, bound exit 124, usage exit 2.
- `scripts/checks-evidence.sh`: takes the factory dir as the grandparent of the project dir. Config exit 5 comes before any gh call. No GREEN shortcut when the list is non-empty. Passes `--factory` and `--bound`; the 124 line names the missing checks.
- `scripts/run-pass.py`: passes `--factory FACTORY_DIR` to ci-wait.sh. Exit 5 becomes an `error` item, not a `ci` babysitter item. Docstring updated in the Config and OPENED paragraphs.
- `migrations/013-required-checks.sh` (new): adds `requiredChecks: []` with its comment inside `autoMerge`.
- `templates/REPO.md`: `stateVersion: 13`, the `requiredChecks` field, and the `requireChecks` comment fix.
- `commands/manage.md`: open-PR pass step 3, Auto-merge checks condition, Decline classes, Mode `babysit` (`--factory`/`--bound 3600` call, exit 5 and exit 124 handling).
- `commands/init.md`: autoMerge step offers `requiredChecks` from the detected workflow names; the Confirm reply lists the offer.
- `docs/guide.md`: babysitter row; `PR` row script list.
- `tests/acceptance/test_required_checks.py` (new), `test_ci_wait.py` (new), `test_required_checks_migration.py` (new).
- `tests/acceptance/test_checks_evidence.py`, `test_run_pass.py`, `test_pass_driver_migration.py` (edited; see below).

## Tests run

- `commands.lint` (bash -n, py_compile, shellcheck -S warning; shellcheck is installed at /usr/bin/shellcheck): pass.
- `python3 -m unittest test_ci_wait test_required_checks test_required_checks_migration test_checks_evidence test_pass_driver_migration test_task_clones_migration test_allow test_allow_coverage test_babysit_start` (from `tests/acceptance`): 104 tests, OK.
- `python3 -m unittest test_run_pass`: 100 tests, OK.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 113 tests, OK, 36 skipped (discord.py is not installed locally, per Tooling gaps).
- I did not run the whole `commands.acceptance` suite; that run belongs to acceptance-test.

Each acceptance spec file I added or edited, run alone from `tests/acceptance` with `timeout`: `test_ci_wait.py`, `test_required_checks.py`, `test_required_checks_migration.py`, `test_checks_evidence.py`, `test_run_pass.py`, `test_pass_driver_migration.py`. Command: `python3 -m unittest <module>`. All pass. `commands.acceptanceSetup` is empty.

Invariants the tests encode:
- A required name passes only when it is present and every matching entry is `pass`. `fail`, `cancel`, and `skipping` fail the run; absent or `pending` keeps polling.
- A name is matched whole against `name` or `workflow`.
- Every required name is enforced.
- A malformed value fails closed (exit 5) before any gh call.
- `--factory` is required.
- `--bound` caps the whole run.
- An empty or absent list is the single watch, as before.
- A logged GREEN does not count when the list is non-empty.
- The migration is idempotent and byte-preserving.

## Pre-existing tests edited

All edits are allowed by the ticket's Scope "Existing tests" rule (pin the old setting in setup; loosen tests that pin `stateVersion` or the pending list).
- `tests/acceptance/test_checks_evidence.py:ChecksEvidenceCase.setUp`: writes a factory REPO.md with `requiredChecks: []`, since the fixture had no state REPO.md. `stub_gh` gains an optional `entries` argument; existing callers are unchanged. No pre-existing assertion changed.
- `tests/acceptance/test_run_pass.py:BatchGateTest.setUp`: asserts that the template-derived factory REPO.md holds `requiredChecks: []`. This is a precondition on the pinned old setting.
- `tests/acceptance/test_pass_driver_migration.py:test_listing_headers_and_template`:
  - the pending list now needs to contain the 012 entry, instead of equalling it;
  - `stateVersion` now needs to be at least 12, instead of equal to 12.

## Doc claims (reread against code)

- **ci-wait.sh header.**
  - "`--factory` ... required": the `[[ -n $repo && -n $pr && -n $factory ]] || usage` check.
  - "the first argument starting with `--` ends the positionals": the `while (($#)) && [[ $1 != --* ]]` loop.
  - "With no required names, it runs one `gh pr checks --watch --fail-fast`": `((${#names[@]})) || exit 0` after the watch.
  - "A name matches each entry whose `name` or `workflow` equals it whole; ... satisfied when it has at least one entry and every one is `pass`; any `fail`, `cancel`, or `skipping` entry fails the run": the python block's `buckets` / `bad` / `waiting` logic.
  - Exit codes 0, 1, 2, 5, 124: `usage()`, `exit "$CONFIG"`, `at_bound`, the python `sys.exit(1)`, and the watch's `exit "$code"`.
  - "the watch's own exit 1 (a check failed) also passes through as 1": `exit "$code"` after the watch.
- **checks-evidence.sh header.**
  - "its grandparent is the factory dir ... before any gh call": `factory=$(dirname "$(dirname "$project")")`, and the required-checks call comes before `gh pr view`.
  - "with it non-empty no logged GREEN counts": `if [[ -z $required && $head == "$recorded" ]]`.
  - "Exit 5 ... no gh call, and the line does not read as qualified": the `checks not judged` echo and `exit "$CONFIG"`.
  - "Exit 124 ... a required check still absent or pending (the line names each)": the `sed` on ci-wait's bound line in the `124)` branch.
- **required-checks.sh header.** Accepted syntax, stdout, exit 0/2/5: `flow()`, `block()`, `item()`, `read()`, `fail()`. Each form is a row in `test_required_checks.py`.
- **run-pass.py docstring.**
  - "autoMerge.requiredChecks is read by ci-wait.sh through required-checks.sh, not here": run-pass.py has no `requiredChecks` reader.
  - "`--factory FACTORY_DIR` ... its config exit 5 ... is an `error` item naming autoMerge.requiredChecks and launches no babysitter": `Pass.ci_wait`, the `rc == CI_WAIT_CONFIG` branch.
- **templates/REPO.md.**
  - "wait for the checks that exist on the PR head to pass before merging": the watch passes on whatever checks exist.
  - "names of checks or workflows that must be present and passing on the head; empty requires only the checks that exist": ci-wait.sh's required-name loop, which is skipped when the list is empty.
- **manage.md.**
  - "exit 0 also means every required check was present on the head and passed, a logged GREEN does not shortcut it, and a required check still absent or pending at the bound is exit 124": ci-wait.sh exit 0 path, the checks-evidence shortcut guard, `at_bound`.
  - "Exit 5 is the config exit": `CONFIG=5` in both scripts.
  - "The bound is the driver's `CODE_FACTORY_DRIVER_CI_TIMEOUT` default": run-pass.py `int(self.env.get("CODE_FACTORY_DRIVER_CI_TIMEOUT") or 3600)`.
  - "matched whole by check or workflow name": the python block.
  - "Exit 124 (checks, or a required check, still pending or absent at the bound)" in the drive-pass wait: checks-evidence 124.
- **init.md.** "`requireChecks` alone waits only on the checks that exist on a PR head, so a workflow that never started does not block a merge": the watch semantics, given as assumed in the ticket's Unverified assumptions.
- **guide.md.**
  - "The wait passes on the checks that exist; only a name in `autoMerge.requiredChecks` must also be present": as above.
  - "`required-checks.sh` (reads `autoMerge.requiredChecks` for both)": called from ci-wait.sh and checks-evidence.sh.

## Pinned outputs

None.

## Bug regression at base

- Base SHA: `8c7cd80c9e06a8b8e306e5e1000579d33268bd50`, in the scratch `regress-ENG-181`, which has since been removed.
- I copied `test_ci_wait.py` and `test_checks_evidence.py` in and ran:
  `python3 -m unittest test_ci_wait.RequiredNamesTest.test_buckets_and_matching test_checks_evidence.RequiredChecksEvidenceTest.test_absent_required_check_is_not_qualified_at_the_bound`
- `test_ci_wait.py:102`, row "only a passing vercel check": `AssertionError: 0 != 124`. The base ci-wait.sh exits 0 with only `vercel` passing and `ci` absent.
- `test_checks_evidence.py:179`: `AssertionError: 0 != 124 : #12: qualified at aaaa... (checks passed)`. The base qualifies the head.
- The mutation `ce-base`/`cw-base` (ci-wait.sh:99 → `exit 0`, the base's single-watch behavior) reproduces this on the branch.

## Mutation checks

- **Where:** scratch `mutate-ENG-181` (created with `checkout.sh scratch ... mutate-ENG-181 eng-181-requirechecks-unrun-workflow eng-181-requirechecks-unrun-workflow` at 4a9e67e, then removed).
- **Driver:** `/tmp/implementer-ENG-181/mutate.py`. Break list: `/tmp/implementer-ENG-181/muts.py`. Logs: `run1.log`, `run2.log`. Each break was applied, the one test was run, the file was reset with `git checkout --`, and the scratch status was confirmed clean before the next break.
- **Tree record:** `tree-record.sh` on the task checkout before creating the scratch printed an empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. After removing the scratch it printed the same empty listing and the same hash. The two match.
- **Provisioning:** none needed. The repo is stdlib Python and bash, with no lockfile install, codegen, or acceptanceSetup.
- **Validity after later commits:** the rebase and the final header-comment commit leave every script and test file the breaks touched unchanged, except a 2-line comment at the top of ci-wait.sh. I confirmed with `git diff 4a9e67e HEAD` over those paths. The ci-wait.sh break lines below are given at the tip (8553e39).
- **Item lines** come from `mutation-items.sh <checkout> origin/main`, run after the last edit.

Break names, file abbreviations, and table columns:
- The table refers to these files by short name:
  - RC = scripts/required-checks.sh
  - CW = scripts/ci-wait.sh
  - CE = scripts/checks-evidence.sh
  - MIG = migrations/013-required-checks.sh
  - TPL = templates/REPO.md
  - RP = scripts/run-pass.py
- Each break's name is also its id in muts.py.
- "Fails at" is the assertion line in the item's own test file, with the subtest row named.

| Item | Break (file:line, change) | Fails at | Stated-choice alternative |
|---|---|---|---|
| test_checks_evidence.py:173 test | CW:99 `exit 0` (base) | :179 | base behavior |
| test_checks_evidence.py:179 | CW:99 `exit 0` (base) | :179 | base behavior |
| test_checks_evidence.py:180 | CE:71 line reads `qualified at $head` | :180 (assert_pin, helper :74) | |
| test_checks_evidence.py:181 | CE:70 `if false` (generic 124 line) | :181 | |
| test_checks_evidence.py:182 | CE:71 extra `echo "missing: ..."` | :182 | |
| test_checks_evidence.py:184 test | CE:52 drop `-z $required &&` | :193 [[ci]] | shortcut honored (base) |
| test_checks_evidence.py:187 row [ci] | CE:52 drop `-z $required &&` | :193 [[ci]] | shortcut honored |
| test_checks_evidence.py:187 row [] | CE:52 `if false` (shortcut never) | :194 [[]] | |
| test_checks_evidence.py:193 | CE:52 drop `-z $required &&` | :193 | |
| test_checks_evidence.py:194 | CE:52 `if false` | :194 | |
| test_checks_evidence.py:196 test | CE:39 `exit 1` | :206 | |
| test_checks_evidence.py:200 row scalar | RC:54 non-list returns `[]` | :206 [scalar] | malformed read as empty list |
| test_checks_evidence.py:200 row no REPO.md | RC:99 OSError returns `[]` | :206 [no REPO.md] | missing file read as empty |
| test_checks_evidence.py:206 | CE:39 `exit 1` | :206 | |
| test_checks_evidence.py:207 | CE:39 line `not qualified at - (...)` | :207 | |
| test_checks_evidence.py:208 | CE:39 drop `autoMerge.` from line | :208 | |
| test_checks_evidence.py:209 | CE:38 `2>/dev/null` on required-checks | :209 | |
| test_checks_evidence.py:210 | CE:38 `gh pr view` before the read | :210 | |
| test_ci_wait.py:79 test | CW:99 `exit 0` (base) | :102 [only a passing vercel check] | base behavior |
| test_ci_wait.py:98 row only a passing vercel check | CW:126 `not buckets or` dropped (absent counts as satisfied) | :102 | |
| test_ci_wait.py:98 row every ci entry pass | CW:135 `exit 7` when all satisfied | :102 | |
| test_ci_wait.py:98 row ci pending | CW:126 pending treated as pass | :102 | |
| test_ci_wait.py:98 row ci fail | CW:123 `fail` dropped from bad set | :102 | |
| test_ci_wait.py:98 row ci cancel | CW:123 `cancel` dropped from bad set | :102 | |
| test_ci_wait.py:98 row ci skipping | CW:123+126 `skipping` counted as pass | :102 | skipping counts as passed |
| test_ci_wait.py:98 row duplicate ci pass and fail | CW:123 `if "pass" in buckets: continue` | :102 | any one pass entry satisfies |
| test_ci_wait.py:98 row duplicate ci pass and pending | CW:123 `if "pass" in buckets: continue` | :102 | any one pass entry satisfies |
| test_ci_wait.py:98 row ci-extra is not ci | CW:122 substring match `name in value` (also: prefix `startswith`, same fail) | :102 | substring / prefix match |
| test_ci_wait.py:98 row workflow ci matches | CW:122 `name == e.get("name")` | :102 | only `name` compared |
| test_ci_wait.py:98 row one of two names absent | CW:121 `for name in names[:1]` | :102 | |
| test_ci_wait.py:98 row both names pass | CW:58 `names=("$listed")` (no split) | :102 | |
| test_ci_wait.py:98 row watch saw no checks yet, then ci passes | CW:95 grep `no checks found` | :102 | |
| test_ci_wait.py:98 row watch saw no checks, --json too | CW:109 drop the no-checks → `[]` branch | :102 | |
| test_ci_wait.py:102 | CW:126 absent counts as satisfied | :102 | |
| test_ci_wait.py:103 | CW:99 `at_bound` right after the watch (no poll) | :103 [only a passing vercel check] | |
| test_ci_wait.py:105 | CW:129 message `did not pass` | :105 [ci fail] | |
| test_ci_wait.py:108 | CW:66 bound line lists `names` not `waiting` | :108 [one of two names absent] | |
| test_ci_wait.py:110 test | CW:95 continue polling after a failed watch | :114 | |
| test_ci_wait.py:114 | CW:95 continue polling after a failed watch | :114 | |
| test_ci_wait.py:115 | CW:91 a `--json` poll before the watch | :115 | |
| test_ci_wait.py:117 test | CW:117 bad JSON read as `[]` | :121 | |
| test_ci_wait.py:121 | CW:117 bad JSON read as `[]` | :121 | |
| test_ci_wait.py:122 | CW:118 message changed | :122 | |
| test_ci_wait.py:124 test | CW:70 `at_bound` exits 1 | :130 | |
| test_ci_wait.py:130 | CW:70 `at_bound` exits 1 | :130 | |
| test_ci_wait.py:131 | CW:137 `pause=$bound` (one long sleep) | :131 | |
| test_ci_wait.py:132 | CW:79+139 bound overrun by 3 s | :132 | polls past the bound |
| test_ci_wait.py:134 test | CW:54 config `exit 1` | :138 | |
| test_ci_wait.py:138 | CW:54 config `exit 1` | :138 | |
| test_ci_wait.py:139 | CW:54 required-checks stderr to /dev/null | :139 | |
| test_ci_wait.py:140 | CW:54 a watch call before `exit "$CONFIG"` | :140 | |
| test_ci_wait.py:144 test | CW:99 `exit 3` with no names | :151 | |
| test_ci_wait.py:147 row (None, 0) | RC:117 absent key fails closed | :151 (value=None, watch=0) | |
| test_ci_wait.py:147 row (None, 8) | RC:117 absent key fails closed | :151 (value=None, watch=8) | |
| test_ci_wait.py:147 row ('[]', 0) | RC:57 `[]` fails closed | :151 (value='[]', watch=0) | |
| test_ci_wait.py:147 row ('[]', 8) | RC:57 `[]` fails closed | :151 (value='[]', watch=8) | |
| test_ci_wait.py:151 | CW:95 watch failure `exit 1` | :151 (watch=8 rows) | |
| test_ci_wait.py:152 | CW:39 default interval 30 | :152 | |
| test_ci_wait.py:156 test | CW:38 arity `== 3` only | :168 | |
| test_ci_wait.py:165 row [repo, pr, --factory] | CW:38 arity `== 3` only | :168 | |
| test_ci_wait.py:165 row [repo, pr, 7, --factory] | CW:38 arity `== 2` only | :168 | |
| test_ci_wait.py:165 row [.., --factory, --bound] | CW:45 `--bound` case removed | :168 | |
| test_ci_wait.py:165 row [.., --bound, --factory] | CW:40 `--factory` must come first | :168 | fixed option order |
| test_ci_wait.py:165 row [.., 7, --factory, --bound] | CW:38 arity `== 2` only | :168 | |
| test_ci_wait.py:165 row [.., 7, --bound, --factory] | CW:40 `--factory` must come first | :168 | fixed option order |
| test_ci_wait.py:168 | CW:38 arity `== 3` only | :168 | |
| test_ci_wait.py:170 | CW:39 `interval=60` (ignores the positional) | :170 | |
| test_ci_wait.py:172 test | CW:50 `-n $factory` dropped | :190 | |
| test_ci_wait.py:187 row no --factory | CW:50 `-n $factory` dropped | :190 | |
| test_ci_wait.py:187 row no --factory with interval | CW:50 `-n $factory` dropped | :190 | |
| test_ci_wait.py:187 row only --bound | CW:50 `-n $factory` dropped | :190 | |
| test_ci_wait.py:187 row --factory without a value | CW:42 `(($# >= 2))` dropped | :190 | |
| test_ci_wait.py:187 row empty --factory | CW:50 `-n $factory` dropped | :190 | |
| test_ci_wait.py:187 row --factory twice | CW:44 duplicate check dropped | :190 | |
| test_ci_wait.py:187 row unknown option | CW:46 `*) ;;` | :190 | |
| test_ci_wait.py:187 row positional after options | CW:42 accept a bare arg among options as the interval | :190 | positionals anywhere |
| test_ci_wait.py:187 row too many positionals | CW:38 arity `>= 2` | :190 | |
| test_ci_wait.py:187 row empty pr | CW:50 `-n $pr` dropped | :190 | |
| test_ci_wait.py:187 row zero interval | CW:51 `^[0-9]+$` | :190 | |
| test_ci_wait.py:187 row non-numeric bound | CW:52 bound check dropped | :190 | |
| test_ci_wait.py:190 | CW:50 `-n $factory` dropped | :190 | |
| test_ci_wait.py:191 | CW:29 usage text changed | :191 | |
| test_ci_wait.py:192 | CW:51 interval check moved after the watch (CW:92) | :192 [zero interval] | |
| test_pass_driver_migration.py:117 | migrations/012-pass-driver.sh:2 `required: yes` | :117 | |
| test_pass_driver_migration.py:124 | TPL:9 `stateVersion: 11` | :124 | |
| test_required_checks.py:36 test | RC:117 final `return ["x"]` | :57 [absent key] | |
| test_required_checks.py:54 row absent key | RC:117 final `return ["x"]` | :57 | |
| test_required_checks.py:54 row absent autoMerge block | RC:106 `return ["x"]` | :57 | |
| test_required_checks.py:54 row empty flow list | RC:57 `return ["x"]` | :57 | |
| test_required_checks.py:54 row bare key with no items | RC:117 always `flow(value)` | :56 | |
| test_required_checks.py:54 row flow list with a quoted name ... | RC:63 quote tracking off | :56 | |
| test_required_checks.py:54 row block list | RC:85 comment-only line not skipped | :56 | |
| test_required_checks.py:54 row trailing comments | RC:40 `strip_comment` returns `text.strip()` | :56 | |
| test_required_checks.py:54 row block list item comment | RC:84 `text = line.strip()` | :56 | |
| test_required_checks.py:54 row a requiredChecks line outside autoMerge | RC:112 `break` → `pass` | :57 | |
| test_required_checks.py:56 | RC:117 always `flow(value)` | :56 | |
| test_required_checks.py:57 | RC:117 final `return ["x"]` | :57 | |
| test_required_checks.py:58 | RC:121 a stderr note on success | :58 | |
| test_required_checks.py:60 test | RC:34 `fail()` exits 0 silently | :79 | malformed read as empty list |
| test_required_checks.py:77 row scalar | RC:54 scalar read as one name | :79 | scalar read as a name |
| test_required_checks.py:77 row quoted scalar | RC:54 scalar read as one name | :79 | |
| test_required_checks.py:77 row unclosed bracket | RC:54 drop `endswith("]")` | :79 | |
| test_required_checks.py:77 row unclosed quote | RC:70 auto-close the open quote | :79 | tolerant parse |
| test_required_checks.py:77 row empty flow item | RC:73 skip empty items | :79 | |
| test_required_checks.py:77 row empty quoted item | RC:46 drop `inner.strip()` | :79 | |
| test_required_checks.py:77 row empty block item | RC:90 skip empty block items | :79 | |
| test_required_checks.py:77 row nested flow item | RC:30 PLAIN allows brackets | :79 | |
| test_required_checks.py:77 row map | RC:54 non-list returns `[]` | :79 | malformed read as empty list |
| test_required_checks.py:77 row block map item | RC:88 non-item line skipped | :79 | |
| test_required_checks.py:77 row autoMerge with a value | RC:108 value check removed | :79 | |
| test_required_checks.py:77 row missing REPO.md | RC:99 OSError returns `[]` | :79 | |
| test_required_checks.py:79 | RC:34 `fail()` exits 0 silently | :79 | |
| test_required_checks.py:80 | RC:33 `fail()` prints the value to stdout | :80 | |
| test_required_checks.py:81 | RC:34 message drops `autoMerge.` | :81 | |
| test_required_checks.py:82 | RC:34 message drops the value | :82 | |
| test_required_checks.py:84 test | RC:22 `(( $# > 1 ))` | :88 | |
| test_required_checks.py:86 row [] | RC:22 `(( $# > 1 ))` | :88 (args=[]) | |
| test_required_checks.py:86 row [a, b] | RC:22 `(( $# < 1 ))` | :88 (args=['a','b']) | |
| test_required_checks.py:86 row [""] | RC:22 drop `[[ -z $1 ]]` | :88 (args=['']) | |
| test_required_checks.py:88 | RC:22 `(( $# > 1 ))` | :88 | |
| test_required_checks.py:89 | RC:23 usage text changed | :89 | |
| test_required_checks_migration.py:17 | MIG renamed `013-required-check.sh` | :17 | |
| test_required_checks_migration.py:53 | MIG:27 missing-file branch exits 1 | :53 | |
| test_required_checks_migration.py:56 test | MIG:47 insert before requireChecks | :72 | |
| test_required_checks_migration.py:57 | TPL:86 second comment line removed | :57 | |
| test_required_checks_migration.py:61 | TPL:88 indented line added after admin | :61 | |
| test_required_checks_migration.py:69 row after requireChecks | MIG:47 `at = after` | :72 | |
| test_required_checks_migration.py:69 row after requireChecks' comment lines | MIG:48 continuation-skip loop removed | :72 | |
| test_required_checks_migration.py:69 row at the block's end | MIG:52 block-end loop removed | :72 | |
| test_required_checks_migration.py:72 | MIG:47 `at = after` | :72 | |
| test_required_checks_migration.py:73 | MIG:63 message drops `where` | :73 | |
| test_required_checks_migration.py:75 | MIG:42 existing-key regex misspelt (not idempotent) | :75 | |
| test_required_checks_migration.py:77 test | MIG:42 `if False:` (always add) | :84 | |
| test_required_checks_migration.py:79 row " []" | MIG:42 `if False:` | :84 | |
| test_required_checks_migration.py:79 row " [ci, ...] # ours" | MIG:42 `if False:` | :84 | |
| test_required_checks_migration.py:79 row "\n    - ci" (bare key) | MIG:42 regex needs a space after the colon | :84 | |
| test_required_checks_migration.py:84 | MIG:42 `if False:` | :84 | |
| test_required_checks_migration.py:85 | MIG:43 message changed | :85 | |
| test_required_checks_migration.py:87 test | MIG:27 message changed | :88 | |
| test_required_checks_migration.py:88 | MIG:27 message changed | :88 | |
| test_required_checks_migration.py:89 | MIG:27 creates an empty REPO.md | :89 | |
| test_required_checks_migration.py:94 | MIG:36 message changed | :94 | |
| test_required_checks_migration.py:95 | MIG:36 appends `autoMerge:` | :95 | |
| test_required_checks_migration.py:97 test | scripts/state-version.sh:26 `current + 1 >= target` | :102 | |
| test_required_checks_migration.py:102 | scripts/state-version.sh:26 `current + 1 >= target` | :102 | |
| test_required_checks_migration.py:103 | MIG:2 `required: yes` | :103 | |
| test_required_checks_migration.py:106 | MIG:2 `required: no` line removed | :106 | |
| test_required_checks_migration.py:107 | MIG:3 `unattended: yes` line removed | :107 | |
| test_required_checks_migration.py:110 | TPL:9 `stateVersion: 12` | :110 | |
| test_required_checks_migration.py:112 test | MIG:13 `(( $# > 1 ))` | :117 | |
| test_required_checks_migration.py:114 row [] | MIG:13 `(( $# > 1 ))` | :117 (args=[]) | |
| test_required_checks_migration.py:114 row [state, x] | MIG:13 `(( $# < 1 ))` | :117 (args=[state,'x']) | |
| test_required_checks_migration.py:117 | MIG:13 `(( $# > 1 ))` | :117 | |
| test_required_checks_migration.py:118 | MIG:14 usage text changed | :118 | |
| test_run_pass.py:1063 | TPL:85 requiredChecks lines removed | :1063 (BatchGateTest.setUp) | |
| test_run_pass.py:1489 test | RP:1347 `elif False:` (config exit → ci item) | :1507 [5] | base behavior |
| test_run_pass.py:1489 row ENG-1/0 | RP:1345 `if rc == -1:` | :1502 [0] | |
| test_run_pass.py:1489 row ENG-2/5 | RP:1347 `elif False:` | :1507 [5] | base behavior |
| test_run_pass.py:1489 row ENG-3/8 | RP:1350 ci item word `failed` | :1507 [8] | |
| test_run_pass.py:1500 | RP:1332 `--factory` args dropped | :1500 [0],[5],[8] | |
| test_run_pass.py:1502 | RP:1345 `if rc == -1:` | :1502 [0] | |
| test_run_pass.py:1503 | RP:1346 log text `passed` | :1503 [0] | |
| test_run_pass.py:1505 | RP:1348 config exit only logs | :1505 [5] | |
| test_run_pass.py:1506 | RP:1348 config exit adds the ci item too | :1506 [5] | |
| test_run_pass.py:1507 | RP:1347 `elif False:` | :1507 [5] | |

Claimed cases from test names, each covered by a row above:
- "before any gh call": test_ci_wait.py:140, test_checks_evidence.py:210.
- "before any json poll": test_ci_wait.py:115.
- "once" (adds the line once): test_required_checks_migration.py:75.
- "one version below and template at least its number": test_required_checks_migration.py:102 and :110.
- "gets the factory": test_run_pass.py:1500.
- "config exit is an error item": test_run_pass.py:1507 [5].
- "exit 5": test_checks_evidence.py:206.

Breaks that first survived, and what I did about each:
- `cw-bound-exit-1`, first written at the loop's bound check: that line is not the path that reaches the bound. I moved the break to `at_bound`'s exit code, and it now fails :130.
- `cw-use-bound-checked-late`: bash arithmetic fails on `1m` before gh runs. I switched it to the interval check, and it now fails :192.
- `mig-bare-key-missed`: this exposed the trailing-space defect in the bare-key row. I fixed the test, and the break now fails :84.
- "one positional" usage row: no single break could fail it, so I replaced it with "empty pr".

## Codegen, build, lint

- codegen: not set. build: not set.
- lint: pass. That includes `shellcheck -S warning` on scripts/*.sh and migrations/*.sh.
- `git diff --stat origin/main` lists only the ticket's files; no tool-made changes.

## Invariant check

- **Merging stays gated:** upheld. No new `gh pr ready`/`merge`/`create` call. The change only adds conditions before a head qualifies, and `merge.sh` is unchanged.
- **State upgrades are never skipped:** upheld. `migrations/013-required-checks.sh` plus `templates/REPO.md` `stateVersion: 13`. `test_task_clones_migration.py` (stateVersion equals the highest migration) passes.
- **Rules agree across agents:** upheld. `agents/`, `pipelines/`, and `references/` hold no `ci-wait`/`checks-evidence`/`requireChecks` statement (grep). Every manage.md statement of the checks condition, the exit codes, and the decline classes now names `requiredChecks` and exit 5. The prose that 8c7cd80 added defers to "the same call Mode `babysit` uses".
- **Plugin paths stay portable:** upheld. The new call uses `${CLAUDE_PLUGIN_ROOT}/scripts/ci-wait.sh`.
- **LESSONS (fail closed):** a malformed or unreadable value and a missing REPO.md exit 5 before any gh call, never the empty list.

## Unverified assumptions added

None. The fakes I use are already listed in the ticket's Unverified assumptions:
- `--json` printing JSON with a non-zero exit;
- the `no checks reported` stderr;
- the `bucket` values;
- watch exit 0 while a workflow has not started.

## Out-of-scope findings

- `scripts/ci-wait.sh:139`: `((bound - SECONDS > 0)) || at_bound` in the poll loop is never the line that ends a run in tests; `bounded_gh` reaches the bound first. It stays because it keeps `sleep` from getting a zero or negative pause. No action needed.
- The base moved during the run. checkout.sh `task` does not rebase onto `<base>`, so I rebased by hand onto 8c7cd80 and resolved the docs/guide.md conflict. ENG-180 has not landed a migration on the base yet. If it lands one first, renumber 013 per the ticket: the migration file, `stateVersion`, and any test that names the migration path. The tests find the migration by glob and do not pin the number.

## Verdict
verdict: needs_review
tip: 8553e3920400f11b0b86546c714dba4264de9e5a
