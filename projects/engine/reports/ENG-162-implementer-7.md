# ENG-162 implementer report 7 (Rework 1)

- Ticket ENG-162, branch `eng-162-mutation-items-script`, tip `9e5d0c5992604c33545962bf8a5903b3ccba2e06` (three commits on origin/main e385c63), checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-162-mutation-items-script`.
- `checkout.sh task` reused the checkout at 1a2c709. There was no `origin/eng-162-mutation-items-script` ref, so the own-commit check was skipped (common.md Skips).
- I ticked all 11 Rework 1 Required-fixes boxes in the ticket.

## Files touched (this pass)
- `scripts/mutation-items.sh`: the diff now runs from the merge-base of `<base>` and HEAD (exit 1 with `no merge-base of <base> and HEAD` when there is none). The header says this, and the exits line names the new exit 1 case. A new `scan()` helper blanks strings and the trailing comment and tracks a multi-line string across lines (Python `"""` and `'''`, JS/TS backtick). `classify` skips any line that starts inside such a string. `Lang` now has `comment` (a token), `quotes`, and `multiline` in place of the `STRING` and comment regexes.
- `tests/acceptance/test_mutation_items.py`: three new `RECOGNIZED` rows (Python `"""`, Python `'''`, JS template literal; each expects `[]`). The `:126` assertion now compares the whole list, using the verbatim text from the fix (now line 129). New test `test_base_changes_after_the_fork_are_not_items`.
- `CHANGELOG.md`: the bullet now says "since its merge-base with the base" and that a line inside a Python triple-quoted string or a JS/TS template literal is not an item. I reread the whole entry against the branch diff and the rest of it still holds.

## Tests
- `cd tests/acceptance && python3 -m unittest test_mutation_items test_allow_coverage`: 30 run, OK (11 in `test_mutation_items`).
- `commands.unit`: 113 run, OK (36 skipped, discord.py not installed).
- `commands.lint`: OK (bash -n, py_compile, shellcheck -S warning).
- No codegen or build is set.
- Single-spec command for the acceptance spec I edited: `cd tests/acceptance && timeout 300 python3 -m unittest test_mutation_items`: 11 OK. I did not run the whole acceptance suite (that run belongs to acceptance-test).
- Invariants the tests encode:
  - recognition for every listed pattern
  - lines inside a multi-line string are not items
  - new-side line numbers
  - committed work is read against the base
  - untracked files are read
  - the range is the merge-base, not the base tip
  - a changed line counts
  - a move or re-indent prints nothing
  - one-to-one pairing
  - only test files are read
  - an unrecognized test file is named on stderr
  - exit codes 2 and 1, with empty stdout
- Pre-existing tests edited: none outside this branch's own spec.

## Doc claims
- Header: "The items come from `git diff -U0` against the merge-base of <base> and HEAD": `scripts/mutation-items.sh:27`, which sets `sha=$(git merge-base "$sha" HEAD)`, and `:184`, which diffs `base`.
- Header: "A line inside a Python triple-quoted string or a JS/TS template literal is not an item": `LANGS` `multiline` for `py` and `js`, `scan()`, and the `inside_string` branch in `classify`.
- Header exits: "1 ... <base> and HEAD have no merge-base": `:27`.
- CHANGELOG: "adds or changes since its merge-base with the base", and "a line inside a Python triple-quoted string or JS/TS template literal, is not an item": same code as above.

## Mutation checks
**Setup**
- Ran in the scratch `mutate-ENG-162` (`checkout.sh scratch ... mutate-ENG-162 eng-162-mutation-items-script eng-162-mutation-items-script`, created at 9e5d0c5).
- The task checkout was clean, so nothing was copied in.
- Provisioning: none needed (stdlib python3 and git; no codegen; no `acceptanceSetup`).
- Runner: `/tmp/eng162-mut/run.py` with `/tmp/eng162-mut/breaks.py`, both outside every checkout. For each break it edits one line, runs only the named test (`python3 -m unittest test_mutation_items.MutationItemsTest.<test>` in the scratch's `tests/acceptance`), parses the failing subtest and the test-file traceback lines, then runs `git checkout -- <file>` and `git diff --exit-code`. All resets were clean ("reset clean").
- I removed the scratch with `checkout.sh remove` afterwards.

**`tree-record.sh`** on the task checkout, before and after: empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. They match.

**Items** come from `mutation-items.sh <task checkout> origin/main` at 9e5d0c5. Test-file line numbers are current (the fix's `:100` is now `:103`, `:126` is `:129`, and so on). Script line numbers are those of 9e5d0c5.

| Item (file:line kind) | Break (scripts/mutation-items.sh line: change) | Failing assertion (file:line) |
|---|---|---|
| test_mutation_items.py:103 assertion (helper returncode 0) | :213 `print(...)` -> `print(...); sys.exit(1)` | :103 (`1 != 0`, reached from :178) |
| :115 test (recognition) | each recognition break below | :122 |
| :117 row subTest, row js (`a.test.ts`) | :46 `(?:it\|test)` -> `(?:test)` | :122 (language='js') |
| :117 row python (`test_a.py`) | :51 `def\s+test_` -> `def\s+tesZ_` | :122 (language='python') |
| :117 row go (`a_test.go`) | :57 `Test\w*\(` -> `TesZ\w*\(` | :122 (language='go') |
| :117 row shell test dir (`tests/a.bats`) | :62 `^@test\b` -> `^@tesZ\b` | :122 (language='shell test dir') |
| :117 row python double triple-quoted string (:79) | :55 multiline `{'"""', "'''"}` -> `{"'''"}` | :122 (prints `tests/test_s.py:2 assertion assert 1`) |
| :117 row python single triple-quoted string (:80) | :55 -> `{'"""'}` | :122 (same line printed) |
| :117 row js template literal (:81) | :48 multiline ``{"`"}`` -> `set()` | :122 (prints `s.test.ts:2 assertion expect(1);`) |
| :122 assertion | every recognition break | :122 |
| claimed: `it(` | :46 `(?:it\|test)` -> `(?:test)` | :122 js |
| claimed: `test(` | :46 -> `(?:it)` | :122 js |
| claimed: `.each` modifier on `it.each(` | :46 drop `\|each` | :122 js |
| claimed: `.each` rows | :48 `\.each\s*\(` -> `\.eachZ\s*\(` | :122 js |
| claimed: `expect(` | :47 `expect(?:` -> `expectZ(?:` | :122 js |
| claimed: `parametrize` | :50 drop `\bparametrize\(\|` | :122 python |
| claimed: `subTest` | :50 drop `\|\bself\.subTest\(` | :122 python |
| claimed: parametrize rows | :54 `^(?:[(\[{]\|pytest\.param\()` -> `^(?:Z)` | :122 python |
| claimed: `assert` | :52 drop `^assert\b\|` | :122 python |
| claimed: `self.assert*` | :52 drop `\|\bself\.assert\w*\(` | :122 python |
| claimed: `func Test` | :57 `TesZ` | :122 go |
| claimed: `t.Error` | :58 drop `Error\|Errorf\|` | :122 go |
| claimed: `t.Fatal` | :58 drop `Fatal\|Fatalf\|` | :122 go |
| claimed: `require` | :58 `(?:require\|assert)` -> `(?:assert)` | :122 go |
| claimed: `assert.` (Go) | :58 -> `(?:require)` | :122 go |
| claimed: Go table rows (struct) | :59 `^(?!func\b)` -> `^Z(?!func\b)`; also :60 `^(?:\{\|` -> `^(?:Z\|` | :122 go |
| claimed: Go map rows | :60 drop `\|"[^"]*"\s*:\s*\{` | :122 go (missing `a_test.go:18 row`) |
| claimed: bats assert | :63 `^asserZ` | :122 shell test dir |
| :126 test committed work | :185 and :186 breaks below | :129, :130 |
| :129 assertion (whole list) | :185 diff `base` -> `"HEAD"`. Stated choice: the base, not HEAD | :129 (`[] != [four items]`, a list comparison, not IndexError) |
| :130 assertion `items("HEAD") == []` | :186 drop `"--others", ` (tracked files read in full) | :130 (`[four a.test.ts items] != []`) |
| :132 test base changes after the fork | :27 `sha=$(git merge-base ...) \|\|` -> `true \|\|`. Rejected alternative: the two-dot diff against the base tip | :138 |
| :137 assertion (base tip differs from merge-base) | test-side setup break: line 135 (the commit that advances `main`) -> `pass`. This is the data-condition guard the criterion requires, and no production break can fail it | :137 (`'ea0f...' == 'ea0f...'`) |
| :138 assertion `items("main") == []` | :27 merge-base dropped (as above) | :138 (`['a.test.ts:2 assertion expect(0).toBe(0);'] != []`) |
| :140 test / :144 assertion new-side lines | :111 `new += 1` -> `pass` (hunk-start numbering) | :144 |
| :150 test / :153 assertion changed line | :174 add `if removed: return []`. Rejected alternative: only wholly new lines count | :153 (`[] != [...toBe(5)]`) |
| :155 test / :161 row, case swapped | :177 `if left[text] > 0:` -> `if False:` (no pairing) | :163 (change='swapped') |
| :161 row, case re-indented | :110 added text `line[1:].strip()` -> `line[1:]`. Rejected alternative: untrimmed text. The same no-pairing break also fails it | :163 (change='re-indented') |
| :163 assertion | both breaks above | :163 |
| :165 test / :170 assertion new copy | :177 `left[text] > 0` -> `text in left`. Rejected alternative: text equality alone | :170 (missing `a.test.ts:7`) |
| :175 test / :178 assertion only test files | :79 `ext in JS_EXT and re.search(...)` -> `ext in JS_EXT` | :178 (extra `src/a.ts:1`) |
| :180 test unrecognized file | breaks below | :183, :184, :185 |
| :183 assertion returncode 0 | :202 `% path)` -> `% path); sys.exit(1)` | :183 (`1 != 0`) |
| :184 assertion stdout "" | :202 `sys.stderr.write` -> `sys.stdout.write` | :184 (skip message on stdout; :183 passes) |
| :185 assertion name on stderr | :202 `sys.stderr.write(` -> `(lambda *a: 0)(` (message dropped) | :185 (`not found in ''`; :183 and :184 pass) |
| :187 test usage / :189 row `()` | :23 `$# -eq 2` -> `$# -le 2` (zero args reach `-n $1` under `set -u` and exit 1) | :191 (args=(), `1 != 2`) |
| :189 row `(code,)` | :23 `$# -le 2` (same break) | :191 (`1 != 2`) |
| :189 row `("", "HEAD")` | :23 drop `-n $1 && ` | :191 (`0 != 2`) |
| :189 row `(code, "")` | :23 drop ` && -n $2` | :191 (`1 != 2`) |
| :189 row `(code, "HEAD", "x")` | :23 `$# -eq 2` -> `$# -ge 2` | :191 (`0 != 2`) |
| :191 assertion returncode 2 | the row breaks above | :191 |
| :192 assertion stdout "" | :23 drop `>&2` | :192 (all five rows; usage text on stdout) |
| :194 test failures / :198 row (plain, HEAD) | :25 `exit 1` -> `exit 0` | :201 (`0 != 1`) |
| :198 row (code, no-such-ref) | :26 `exit 1` -> `exit 0` | :201 (`0 != 1`) |
| :198 row (code, --bogus) | :26 `exit 1` -> `exit 0` (same break) | :201 (`0 != 1`) |
| :201 assertion returncode 1 | the row breaks above | :201 |
| :202 assertion stdout "" | :26 drop `>&2` | :202 (`'... no-such-ref does not resolve\n' != ''`) |

I also ran one break that does not fail any test: :26 dropping `--end-of-options`. The `--bogus` row still exits 1, because rev-parse rejects it either way. This break matches no item; that row is failed by the :26 exit break above.

Every printed item and claimed case has a row whose failing line is its own. The one exception is :137, which is failed only by a test-setup break. It is the precondition guard the rework 1 criterion explicitly asks for, so I kept it rather than deleting it.

## Invariant check
- Rules agree across agents: no prompt changed this pass. `implementer.md` and `review.md` still agree on the unit. Their wording ("on the range you review", "against the base") stays true with the merge-base range.
- Merging stays gated: upheld (the script calls no `gh`).
- Plugin paths stay portable: upheld (no prompt edits).

## Unverified assumptions added
None.

## Out-of-scope findings
- `scripts/mutation-items.sh` does not track Go raw strings (backticks spanning lines), so their lines can still be read as items. Bash heredoc bodies in `.sh` and `.bats` files have the same gap. The ticket names only Python and JS.
- No acceptance case covers the new `no merge-base` exit 1 (`scripts/mutation-items.sh:27`, for unrelated histories). The fix did not ask for one.

## Status
needs_review
