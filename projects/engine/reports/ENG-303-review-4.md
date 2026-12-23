# ENG-303 review 4

- Branch `eng-303-port-mutation-items`, tip 69c515745e6948cad7e0835310b257448925b835, base `origin/main` 2c1610790a35209e655113371b8a35fe4e1da1ad (merge-base equals the base tip). Full review (first review of the ticket).
- Scratch: `review-eng-303-port-mutation-items`.

## Blocking findings

1. `tests/acceptance/test_mutation_items_model.py:7-8` - test (text) - the module docstring says "A report's hash and items come from the impl's own listing of the state". The code does not do that. `listed_hash()` (:93-97) always runs the live script (the `.py` when it exists, else the live `.sh`), whichever impl is under test. The item row is the fixed constant `ITEM` (:17, :108), not taken from any listing. This is a comment sentence the diff adds that the code contradicts. It also hides a real property: because the hash comes from the `.py`, the `sh` impl's `check-clean` transitions double as a cross-impl hash check. Direction: replace the sentence "A report's hash and items come from the impl's own listing of the state, which is what a recorded run would quote." with exactly:
   "A report's hash comes from the live script's listing of the state (the `.py` once it exists), as a recorded run would quote it, whichever impl runs the input, so a `check` transition run on the archived `.sh` also fails when the two impls hash a state differently; its item row names `a.test.ts:1`, the one item of every state that lists one."
   Facts kept: the hash is the one a recorded run would quote. Facts dropped as the defect: "the impl's own listing", and "items come from the listing".
2. `agents/implementer.md:76`, `agents/implementer.md:164`, `agents/review.md:105` - contract (text) - the three changed call lines read `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/mutation-items.py`, with the path unquoted. Ticket Scope 3 asks for each call to become `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/mutation-items.py" ...`, and manage.md Plugin script calls (commands/manage.md:39-40) gives the shape as `python3` then `"${CLAUDE_PLUGIN_ROOT}/scripts/<script>"`. `commands/manage.md:428` already uses the quoted form, so the three prompts now state one call two ways. Direction: in each of the three lines, replace `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/mutation-items.py` with exactly `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/mutation-items.py"` and change nothing else. Facts kept: the interpreter, the path, and every argument that follows.
3. `$PROJECT_DIR/reports/ENG-303-implementer-3.md` Mutation checks - test - three `test` items have no claim row (first cell `claim <file:line>`) for the claims their names make:
   - `test_mutation_items_port.py:72` ("check matches the original for each problem"): its six per-problem claim rows are keyed `claim ...:85` and `claim ...:92`. Those are subTest rows, not the test item.
   - `test_mutation_items_port.py:101` ("a stdlib-named module beside the script is not imported"): no claim row.
   - `test_mutation_items_port.py:112` ("a failed git command is not an empty diff"): no claim row.

   The breaks exist already. Each item row names them in prose, and `del sys.path[0]` changed to `pass` fails :109, while `if code:` changed to `if False:` fails :121. They are just not recorded as claim rows. Direction: in the next implementer report's Mutation checks:
   - key the six problem claim rows (complete record, none row, stale hash, no item row, missing at line, missing section, unreadable report) as `claim tests/acceptance/test_mutation_items_port.py:72 <problem>`;
   - add `claim tests/acceptance/test_mutation_items_port.py:101 a stdlib-named module beside the script is not imported`, with the break `del sys.path[0]` changed to `pass` and failing line `:109`;
   - add `claim tests/acceptance/test_mutation_items_port.py:112 a failed git command is not an empty diff`, with the break `if code:` changed to `if False:` in `git()` and failing line `:121`.

   The record must be rebuilt anyway, because fix 1 changes a test file and so the hash.

## Decisions requested by the manager

- **`--skip-item --` no longer crashes: accepted, non-blocking.**
  - Reproduced it. `mutation-items.sh check --skip-item -- <tree> origin/main impl-1.md` dies in the heredoc with `AttributeError: 'NoneType' object has no attribute 'group'` (exit 1). The cause is `rest.index("--")`, which finds the skip value first, so `--` lands in `reports` and `number()` fails. The `.py` keeps skips and reports in separate lists, so it treats `--` as an ordinary skip value and prints the problem lines (also exit 1 here).
  - It is acceptable for three reasons:
    - The header, which the design makes the port's contract ("the contract in its docstring header"), says "a skip naming no listed item is ignored". The `.py` meets it and the `.sh` broke it.
    - No caller can produce the input. Review and the manager pass `--skip-item` only with a `file:line` from the listing, and a listing item always has the form `path:<n>`, never `--`.
    - Keeping the bug would mean coding a deliberate traceback.
  - The design rule "a port never fixes behavior" is aimed at quirks the model records. This one is outside the documented contract, so I do not count the change as a contract violation.
  - The manager should name the change in the PR description. No BACKLOG follow-up is needed, since nothing is left to fix.
- **1058-line `models/mutation-items.json`: accepted, non-blocking.**
  - It is one field per line. That matches the other generated models (`discovery.json` 1776 lines, `drive-loop.json` 2170, `question-bot.json` 1521, which differ only in indent width 1 vs 2) rather than the hand-written compact ones (`lock.json`).
  - Size comes from totality: 8 states x 22 inputs, with 11 `*` inputs and 88 per-state transitions.
  - Only `modelcheck.load_model` reads the file, and the content reads correctly; I checked every transition summarized below.
  - Reformatting it would only churn the diff.

## Acceptance criteria

1. Model loads, passes on the live `.sh` before deletion, both impls after, `origin.commit` is the base tip - **pass**. `origin.commit` is 2c16107..., equal to `origin/main` and the merge-base. The runs come from the implementer record: 199 model tests OK, and the full suite 151/151 at the tip, where the `.sh` is deleted, so `sh` ran from the archive. Review runs no acceptance tests.
2. The model covers Scope item 1 and every exit code - **pass**.
   - Listing: every state lists. A non-test change prints only the `at` line. Tracked, staged, and untracked states print `a.test.ts:1 test ...`. `skipped-kind` prints the stderr skip line with exit 0. `moved-line` prints no item.
   - Listing failures: plain dir, bad base, and orphan base each exit 1 with empty stdout.
   - Usage: one argument, empty argument, and `check HEAD` as a checkout each behave as the ticket says.
   - Check mode: clean, missing row, none row, stale, `--skip-hash`, `--skip-item`, no section, no at line, unreadable, newest, bad base, plain dir, report name, empty argument, and empty `--skip-item` value are all present. Exits 0, 1, and 2 each appear.
   - Two limits, not blockers. "A non-test file never changes the hash" is shown only as a hash shape, since a regex cannot compare hashes; the port test covers it by comparing against the archived `.sh`. "A `--skip-item` with no value" is modelled as an empty value.
3. Listing and hash parity in six states - **pass**. `test_listing_and_hash_match_the_original_in_each_work_tree_state` compares the full stdout, hash included. My own probe compared the `.py` with the `.sh` on this branch against `origin/main~80`: 2532 lines, stdout and stderr byte-identical apart from the script name.
4. `check` parity, skips remove only their problem, numeric newest - **pass, by code reading** for "only". The comparison body is moved verbatim, and `skip_hash` and `skipped` each feed one place (:370, :373). Parity per problem comes from the port test. The numeric newest rule comes from the model's `check-newest` (impl-9 complete, impl-10 stale; a string sort would pick impl-9 and exit 0). No test shows that `--skip-hash` leaves a missing row standing, or that `--skip-item` leaves a stale hash; that is a coverage note for acceptance-test.
5. No second copy of the script - **pass**. `check_mode` calls `resolve` and `listing` in process (:418-419). Model `check-plain-dir` covers exit 1, empty stdout, and the `{script}: ... is not a git work tree` line.
6. Exit 1 on listing failures, exit 2 on usage, messages name `.py` - **pass** (model transitions; every message uses `NAME` = `mutation-items.py`).
7. A failed git command exits 1 with no items - **pass** (`test_a_failed_git_command_is_not_an_empty_diff`, with a control assertion at :114).
8. A stdlib-named module in the work tree or cwd does not change the output - **pass**. The beside-the-script case is tested (:101). I probed the cwd case: running from a directory holding raising `re.py`, `hashlib.py`, and `subprocess.py` printed the same `at 69c51574... 9514b1986c9a2dac` as the `.sh`, exit 0. The work tree is never on `sys.path`.
9. The three existing tests pass against the `.py` with assertions unchanged - **pass**. The diff shows only the `SCRIPT` constant changed in each; the runs come from the implementer record.
10. No `mutation-items.sh` left in the three prompts, and calls run through `python3` - **pass**. A grep found none left in `agents/`, `commands/`, `pipelines/`, or `references/`. The quoting departs from Scope 3 (finding 2).
11. Suite, allow coverage, load budget, `py_compile` - **pass**. I ran `commands.lint` (py_compile, allow coverage 20 OK, load budget 8 OK, migration-check) in the scratch; the suite result comes from the implementer record.
12. No INVARIANTS.md regressions - **pass** (below).

## Invariants touched

- Rules agree across agents: **holds** in meaning; every statement names the `.py` call. Quoting is inconsistent (finding 2).
- Plugin paths stay portable: **holds**; every call keeps `${CLAUDE_PLUGIN_ROOT}`.
- Merging stays gated: **holds**. The script only reads a work tree and report files, and makes no `gh` call.
- State upgrades are never skipped: not touched. No REPO.md field or state format changed; the allow table was not edited.

## Mutation record

- `mutation-items.sh check <task checkout> origin/main ENG-303-implementer-3.md` (no acceptance-test report exists, so no skips) printed only the stderr skip line for the JSON model, exit 0. Every item has an item row and the hash `9514b1986c9a2dac` is current.
- I read every row. The failing lines are each item's own assertion, or the `assert_same` helper's assertion (:41/:42) reached through the call line, which is acceptable. Claim rows for :44 and :192 are complete. The claim-row gap is finding 3.
- The Source line says `mutation-items.sh . origin/main` at a tip where the `.sh` is deleted. Presumably the plugin's main-checkout `.sh` was run; it prints the same line, so the record is unaffected.

## Bot reconciliation

No `reviewBot` block in REPO.md; skipped.

## Non-blocking notes

- A second fixed `.sh` failure. `check` with a listing over about 128 KB (around 1200 items) fails in the `.sh` with `python3: Argument list too long`, exit 126 (an undocumented exit). The listing is passed as one argv string, and `MAX_ARG_STRLEN` caps a single argument. I reproduced it on this tree against `origin/main~80`: the `.sh` exits 126, the `.py` prints the problem lines and exits 1. A big ticket can hit this. The `.py` follows the header, so it falls under the same reasoning as the `--skip-item --` decision; worth naming in the PR description too.
- Environment: the heredocs ran under `python3 -I`, which ignores `PYTHONPATH`, `PYTHONIOENCODING`, `PYTHONUTF8`, and `PYTHONSAFEPATH`. The `.py` honors them. A `PYTHONPATH` entry holding a stdlib-named module would shadow the stdlib, and under `PYTHONSAFEPATH=1` the `del sys.path[0]` at :59-60 removes the first real entry instead of the script dir. No factory caller sets these, so this is a note, not a finding. A guard such as `if sys.path and os.path.realpath(sys.path[0]) == os.path.dirname(os.path.realpath(__file__))` would make the deletion exact.
- A git that cannot start: the `.sh` heredoc's `git()` raised a traceback, exit 1. `run_git` returns 127, which prints `git diff failed`, exit 1. The exit code is the same and the message is better. `directory_state` (:229) still calls `subprocess.run` directly, as the original did.
- `ModelOriginTest` (:191-194) will always hold after merge. It can fail and the record covers it.

## Coverage

- Files reviewed:
  - `scripts/mutation-items.py`, in full. I diffed it against the `.sh` heredocs and wrapper, and diffed the docstring against the old header: identical apart from the name.
  - `tests/acceptance/test_mutation_items_model.py`, `test_mutation_items_port.py`, and `models/mutation-items.json`, with every transition summarized.
  - The three `SCRIPT` edits.
  - `agents/implementer.md`, `agents/review.md`, `commands/manage.md`.
- Siblings compared: `scripts/tree-record.py:46-61` and `scripts/batch-risk.py:23-41` (main shape), and `tests/acceptance/test_stale_body_port.py` (a port-parity test file exists as precedent).
- REPO.md Review checklist: Every diff (no REPO.md field change; `${CLAUDE_PLUGIN_ROOT}` kept; rules consistent apart from finding 2), Engine prompts (the call lines run in a fresh scratch; inputs are placeholders), Scripts (usage header matches the parsing and exits; every git call runs with `-C top` or `-C checkout`; no destructive step).
- Not reviewed: no UI, since `commands.preview` is empty. I ran no acceptance tests (role rule), so the suite and model results rest on the implementer record.

## Required fixes

- [ ] tests/acceptance/test_mutation_items_model.py:7 - (text) Replace "A report's hash and items come from the impl's own listing of the state, which is what a recorded run would quote." with exactly: "A report's hash comes from the live script's listing of the state (the `.py` once it exists), as a recorded run would quote it, whichever impl runs the input, so a `check` transition run on the archived `.sh` also fails when the two impls hash a state differently; its item row names `a.test.ts:1`, the one item of every state that lists one."
- [ ] agents/implementer.md:76 - (text) Replace `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/mutation-items.py` with exactly `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/mutation-items.py"`; change nothing else on the line.
- [ ] agents/implementer.md:164 - (text) Replace `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/mutation-items.py` with exactly `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/mutation-items.py"`; change nothing else on the line.
- [ ] agents/review.md:105 - (text) Replace `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/mutation-items.py` with exactly `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/mutation-items.py"`; change nothing else on the line.
- [ ] reports/ENG-303-implementer-<next>.md Mutation checks - Rebuild the record at the new tip, since fix 1 changes the hash. Key the problem claim rows as `claim tests/acceptance/test_mutation_items_port.py:72 <problem>` (not `:85`/`:92`). Add `claim tests/acceptance/test_mutation_items_port.py:101 a stdlib-named module beside the script is not imported` (break `del sys.path[0]` to `pass`, failing `:109`) and `claim tests/acceptance/test_mutation_items_port.py:112 a failed git command is not an empty diff` (break `if code:` to `if False:` in `git()`, failing `:121`), with line numbers updated if fix 1 shifts them.

## Verdict

verdict: REQUEST_CHANGES
tip: 69c515745e6948cad7e0835310b257448925b835
text-only: no
