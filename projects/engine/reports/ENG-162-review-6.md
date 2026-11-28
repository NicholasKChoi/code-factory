# ENG-162 review 6

Branch `eng-162-mutation-items-script`, tip `1a2c7099907024ab58db825ab018a1a929ddecc1`, base `origin/main` (e385c63, equal to the merge-base). Full review (first review). Type: Chore.

**Verdict: REQUEST CHANGES**

## Blocking findings

1. `scripts/mutation-items.sh:152-153` - correctness - The script diffs `git diff -U0 <base>` (base tree against the work tree), not the merge-base range review reads (`<base>...HEAD`). When the base moves after the fork, every test line the base changed shows up as an added item in the branch, and a line the base added can pair away (drop) a real branch item of the same text. Probe: a repo where `feature` changes no test file and `main` later changes `a.test.ts` line 2; `mutation-items.sh . main` prints `a.test.ts:2 assertion expect(1).toBe(1);`, while the same call with `$(git merge-base main HEAD)` prints nothing. - Why it matters: review.md now treats every printed item without a row as a blocking `test` finding, and the factory's base (`origin/main`) routinely moves while a task waits, so review would bounce correct records. Neither the implementer's nor review's `<base>` would match what review reads. - Direction: resolve the merge-base in the script, e.g. after line 25 `sha=$(git -C "$top" merge-base "$sha" HEAD) || { echo "mutation-items.sh: no merge-base of $2 and HEAD" >&2; exit 1; }`, update the header (line 10: "`git diff -U0` against the merge-base of `<base>` and HEAD"), and add an acceptance case: commit a test file, branch, then advance the base branch with a change to a line of that test file, check out the branch, assert `items(<base branch>) == []`. It fails on the current line 152 (prints the base's changed line); precondition: the base changed a test line after the fork (assert the base tip differs from the merge-base first). Ticket Scope says "reads `git -C <checkout> diff -U0 <base>`" but also that review runs it "against the same base range it reviews"; the merge-base form satisfies both. If the owner wants the literal two-dot form, this becomes NEEDS_SPEC.

2. `scripts/mutation-items.sh:114-130` - correctness - `classify` matches patterns on every line with no multi-line string state, so lines inside a Python triple-quoted string (and a multi-line JS template literal) are reported as items. On this branch's own spec, `mutation-items.sh . origin/main` prints the fixture string contents `tests/acceptance/test_mutation_items.py:26 test def test_a(self):`, `:27`, `:28`, `:29`, `:32`, `:33`, `:34`, `:36`, and `:56 assertion assert.True(t, true)` (Go text matched by the Python `^assert\b`). Minimal probe: untracked `tests/test_s.py` holding `X = """\nassert 1\n"""` prints `tests/test_s.py:2 assertion assert 1`. - Why it matters: this repo's acceptance tests embed fixtures in triple-quoted strings everywhere; each spurious item is a mandatory row under the new implementer and review rules, so a correct record gets bounced. - Direction: in `classify`, track whether a line opens or stays inside a `"""`/`'''` string (Python) or a backtick template literal (JS) and skip classification for lines inside it; add a recognition case with the probe file above, expected `[]` (current output: `["tests/test_s.py:2 assertion assert 1"]`).

3. `tests/acceptance/test_mutation_items.py` - test - Items of the checked unit have no failing break in the implementer's record (`ENG-162-implementer-5.md` Mutation checks):
   - `:100` (helper `assertEqual(done.returncode, 0, ...)`): no break. Break: `sys.exit(1)` after the print at script line 181; returncode 0 -> 1.
   - `:126`: the recorded break (diff against HEAD) makes `items(base)` empty, so it fails with IndexError on `[0]`, not on the comparison. Assert the whole list: `self.assertEqual(self.items(base), ["a.test.ts:1 test it('a', () => {", "a.test.ts:2 assertion expect(1).toBe(1);", "a.test.ts:4 test it('b', () => {", "a.test.ts:5 assertion expect(2).toBe(2);"])`; under the break the value goes from that list to `[]`.
   - `:127` (`items("HEAD") == []`): no break. Break: script line 154 `ls-files --others` -> `ls-files` (tracked files read in full); value goes from `[]` to the four `a.test.ts` items.
   - `:172`, `:173`: no break. Break for 173: script line 170 writes the skip message to stdout; stdout goes from `""` to `mutation-items.sh: skipped tests/data.json: ...`. Break for 172: `sys.exit(1)` after the skip message; returncode 0 -> 1.
   - `:177` row `()`: the recorded break `$# -ge 1` still exits 2 for zero arguments, so that row has no failing break. Break: line 22 `$# -eq 2` -> `$# -le 2`; zero args then reach `-n $1` under `set -u` and exit 1 instead of 2.
   - `:181` (usage stdout `""`): no break. Break: drop `>&2` on line 22; stdout goes from `""` to the usage line.
   - `:186` not-a-worktree row: the report says it was not broken. Break: line 24 `exit 1` -> `exit 0`; returncode 1 -> 0.
   - `:191` (stdout `""` on exit 1): no break. Break: drop `>&2` on line 25; stdout goes from `""` to the `does not resolve` message for the `no-such-ref` row.
   Record each with the failing assertion's `file:line`. Also, the record does not use the format this branch writes into `agents/implementer.md` (item `file:line`, break `file:line` and change, failing assertion `file:line`); rewrite it in that format against the script's output once findings 1-2 are fixed.

## Spec gaps

None blocking. Finding 1 becomes NEEDS_SPEC only if the owner keeps the literal two-dot `git diff <base>`.

## Acceptance criteria

- Recognition per language and per pattern, new-side lines: pass (`test_every_recognition_pattern_in_a_new_untracked_file`, `test_lines_are_new_side_numbers_of_the_added_lines`; per-pattern breaks recorded). The script over-recognizes inside strings (finding 2).
- Untracked new test file read: pass (recognition test writes untracked files; break recorded).
- New copy of a removed assertion vs pure move: pass (`test_new_copy_of_a_removed_assertion_is_still_an_item`, text-equality alternative recorded).
- allow.sh rule and test_allow_coverage: pass by code read (rule at `scripts/allow.sh:68`, header updated); the implementer's full acceptance run records test_allow_coverage OK. Not re-run (review runs no acceptance).
- Changed assertion printed: pass (`test_changed_assertion_is_an_item`).
- Move/re-indent prints none: pass (`test_moved_or_reindented_tests_are_not_items`).
- Non-test-only or empty diff prints nothing, mixed lists test files only: pass, with gaps: the empty case rests on `:127`, which has no recorded break (finding 3); the only-non-test-files case is covered only through the mixed case.
- Unrecognized kind on stderr, exit 0: pass for the stderr claim; `:172`/`:173` unbroken (finding 3).
- Exit codes 2 and 1 with empty stdout: code correct; tests have unbroken rows and assertions (finding 3).
- implementer.md Mutation checks table, no "one entry per break": pass (`agents/implementer.md:147-155`; grep finds the phrase only in `agents/acceptance-test.md`, out of scope).
- review.md Contract compares the table with script output: pass (`agents/review.md:101-106`), but the range it compares is wrong until finding 1 is fixed.
- guide.md GATES row: pass.
- bash -n, shellcheck, commands.lint: pass (run here, clean). commands.acceptance: unverified by review (not run by this gate); implementer recorded it OK.
- No INVARIANTS.md regressions: pass.

Chore check: no pre-existing test edited; no behavior the owner sees changes (internal record format plus a new script). Holds.

## Invariants

- Rules agree across agents: holds within scope; acceptance-test.md keeps "one entry per break" by ticket scope (separate record). See note 1.
- Merging stays gated: holds (script calls no gh).
- Plugin paths stay portable: holds (`${CLAUDE_PLUGIN_ROOT}` in both prompts).
- State upgrades: not touched (no REPO.md field or state format change).

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## Non-blocking notes

1. `agents/review.md:103-104`: "instead of walking the diff" drops review's check of claimed-case rows, which the script cannot print but the implementer's table must hold. Suggest: "...and check the records' tables against its output, plus a row for each case a test's name claims."
2. `scripts/mutation-items.sh:50`: `\bself\.assert\w*\(` is a search, not anchored, so a commented-out `# self.assertEqual(` line counts as an assertion.
3. Python `self.subTest(` lines are reported as one `row` item while the data rows of the loop's tuple are not; consistent with the ticket's wording, but the table's per-row breaks then map onto one item.
4. Out-of-scope (implementer noted): JS template-literal `.each` tables and Go `t.Run(` subtests are not recognized.

## Coverage

Reviewed: `scripts/mutation-items.sh`, `tests/acceptance/test_mutation_items.py`, `scripts/allow.sh`, `agents/implementer.md`, `agents/review.md`, `docs/guide.md`, `CHANGELOG.md` (entry matches the whole branch diff). Ran `commands.lint` (clean) and the script on the branch plus a throwaway probe repo (mktemp, removed). No UI (no `commands.preview`). No LSP. REPO.md Review checklist Every diff and Scripts sections applied; Engine prompts section applied to the two prompt edits.
