# ENG-278 review 6

- Branch `eng-278-port-stale-body`, tip `4c855f3650fef6c066eb97fe4d7923e7fca5b848`, base `origin/main` 0e8336a3. First review of the ticket (full diff).
- Scratch `review-eng-278-port-stale-body` (removed after this report).

## Blocking findings

1. `tests/acceptance/models/stale-body.json:170-176` - contract (text) - all seven `impossible` entries for the `unsaved` input give the same `why`: "unsaved is logged after a rewrite that saved no file, so the PR holds no saved file or open line of another kind". The code contradicts it. `scripts/gate.py:563-564` runs `stale-body unsaved` for any `body: <n> unsaved` line without resolving earlier files first, and `scripts/pr.sh:239-242` saves nothing on that path but leaves files an earlier gate saved. So `unsaved` from `matching`, `stale`, `moved`, `several`, `retry-pending`, and `owner-deleted` can happen in production. For `other-pr`, the state's own description says PR 57 holds nothing, so the stated reason argues the pair is possible. Why it matters: a totality `why` is the model's record of why a pair needs no pinned behavior, and later ports and model edits trust it. The real reason is the one the implementer's report gives: the result is a combined world that no state names, and the script's behavior there is the same line `unsaved-idle` already pins. Direction: replace the `why` value of each of the seven entries with this exact text:
   "not modeled: from this state, unsaved adds an open unsaved line for PR 57 beside the state's own items, a world no state names; the script logs that line whatever else is open, since it checks only for an open unsaved line of PR 57, as unsaved-idle and unsaved-unsaved pin"
   This was checked against `scripts/stale-body.py`: `once()` emits when `(pr, "unsaved", "unsaved")` is absent from `scan()`, and files and other kinds are never read. The current text holds one true fact, that `unsaved` is logged after a rewrite that saved no file, and the replacement drops it on purpose because that fact is the misleading premise.
2. `tests/acceptance/test_stale_body_model.py:151` - test - the name `test_unsaved_line_pattern_names_next_py_only` claims "next.py only", but no implementer report has a `claim tests/acceptance/test_stale_body_model.py:151 ...` row. Item rows 151-156 exist, and row 156's break (the pattern accepts `next\.(py|sh)`) is the rejected alternative, but the record has no claim row. Direction: add to the Mutation checks a claim row `| claim tests/acceptance/test_stale_body_model.py:151 names next.py only | unsaved-idle pattern accepts next\.(py\|sh) (rejected alternative) | tests/acceptance/test_stale_body_model.py:156 |`, from a break run against the current test and model.

## Acceptance criteria

1. Model loads and is total; model test passes for `py` and `sh` (from `origin.commit`): **pass**. This rests on the implementer's recorded run (245 tests, both impls). Review does not run acceptance tests. `origin.commit` is 0e8336a3, the PR base tip, and `origin.path` is `scripts/stale-body.sh`.
2. A transition exists for each named case: **pass**. By reading the JSON:
   - `check-57-open-matching` (retried) and `check-57-patch-fails-matching` → `retry-pending`, then `check-57-patch-fails-retry-pending`, which logs no new line (once).
   - `check-57-open-stale` → `moved`, then `check-57-open-moved`, which logs no new line (once).
   - `check-57-open-several`, which supersedes k=9.
   - `check-57-merged-*` and `check-57-closed-*`, `check-57-read-failed-*`, and `sweep-owner-deleted`.
   - `unsaved-idle` and `unsaved-unsaved`, `resolve-{rewritten,superseded,replaced}-*`, and `open-57-*` and `open-all-*`.
   - 12 `usage-*` inputs with exit 2.
3. Usage errors from `stale-body.py` exit 2, name `stale-body.py`, make no `gh` call, and change no file: **pass**.
   - `UsageTest.test_usage_errors_name_the_script_and_touch_nothing` covers 11 rows, including 100 arguments.
   - The model pins the exact `{script}: <message>` prefix and the usage lines for the `py` impl.
   - Read against the shell's `case ${1-}:$#` matrix: `n = len(argv)` counts the subcommand as `$#` did, so `check` accepts 4-99 arguments. The project-dir and log indexes are equivalent, and the PR check runs before the dir check, as before.
4. `unsaved` logs the `next.py` line; the pattern matches `next.py` and rejects `next.sh`; a later `check` reports an old-form line: **pass** (`unsaved-idle`, `ModelFileTest`, `test_check_reports_an_unsaved_line_written_with_the_old_next_name`).
5. `check` exits 3 with the `open #<n>` lines while an item is open, and 0 otherwise: **pass**. Model transitions pin both exits, for example `check-57-open-moved` (3) and `check-57-open-matching` (0).
6. The decline detail names `stale-body.py`, and an old `.sh` detail is still read: **pass**. See `automerge.py:147,156`, the `test_automerge.py` row, and `test_merge.py:265`. The decline-line parsers are `declines.py`, `merge.sh`, and `automerge.py open`, all through `declines.latest`. They treat the detail as opaque, which I confirmed by reading.
7. With `.sh` deleted, `script_cmd` returns the `.py`, and the callers' tests pass: **pass**. The `.sh` is absent at the tip, `.py` wins in `script_cmd`, and this rests on the implementer's full-suite run (110/110 modules).
8. Existing tests keep their assertions except the automerge detail and stub: **pass**. `test_stale_body.py` changes only helpers (`prepare`, `gh_text`, `argv`). `test_merge.py` only adds a test.
9. No prompt or doc names `stale-body.sh`, and the call line is `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/stale-body.py"`: **pass**. A repo-wide grep finds only the model's `origin.path` and the `test_merge.py` fixture, and `test_allow_coverage.py` passes.
10. `commands.lint`, load-budget, and allow-coverage: **pass**. I ran `commands.lint` in the scratch: `bash -n`, `py_compile`, shellcheck (present), the two prompt tests, and `migration-check.sh`. All are OK.
11. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- **Merging stays gated** (scripts/**, commands/manage.md): holds. The module body is byte-identical to the old heredoc (diffed), and its only `gh` writes are `gh api -X PATCH` on the PR body. There is no ready, merge, or create call.
- **Rules agree across agents** (commands/**, references/**): holds. Every statement naming the script was renamed together (manage.md, upgrade.md, drive.md, merge.md, prs.md), and no stale `.sh` mention remains anywhere.
- **Plugin paths stay portable** (commands/**): holds. The one call line (`prs.md:49`) uses `${CLAUDE_PLUGIN_ROOT}`.
- State upgrades, No owner answer is lost: not touched.

spec-checklist: Key surfaces unaffected; nothing out of scope implemented (`allow` table, migrations, `next` rename untouched); no invented constants (the 99 cap is the shell's own); names fine; no new `gh pr create/ready/merge`; `${CLAUDE_PLUGIN_ROOT}` kept.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so the review bot was skipped.

## Non-blocking notes

- `scripts/stale-body.py:79-80` changes one behavior. The shell accepted `open <dir> ""`, because `[[ -z ${3-} ]] || num "$3"` skipped the check, and it exited 0 with no output. The `.py` calls `num("")` and exits 2. No production caller passes an empty PR (`run-pass.py:460` and the prompts call `open "$PROJECT_DIR"`), so this is a note only. If the port must keep every quirk, use `if n == 3 and argv[2]:`.
- `scripts/stale-body.py:82` sets the validation index `first`, and the check branch reuses the same name for the file's first line (`first = f.readline()`). This is harmless but reads oddly.
- 5 of the 7 sibling model tests (`test_allow_model.py:102`, `test_test_parallel_model.py:142`, and others) have a `ModelOriginTest` asserting the live `.sh` is gone. `test_stale_body_model.py` has none, so nothing fails if `scripts/stale-body.sh` reappears.
- `UsageTest` checks "touches nothing" by the `reports/` listing, the `gh` calls, and empty stdout. A silent append to the existing run log would not be caught, but every log write in the script goes through `emit()`, which also prints.

## Coverage

- I read all 15 changed files in full in the diff.
- I diffed the moved heredoc body line by line against `origin/main:scripts/stale-body.sh`: identical.
- I read the callers `gate.py:239,553-567`, `automerge.py:141-156`, `run-pass.py:460`, and `pr.sh:239-246`, plus the decline parsers.
- I compared the sibling model tests (`test_allow_model.py`, `test_test_parallel_model.py`, `test_design_ahead_model.py`) and `modelcheck.py` `ModelCase`.
- I ran `mutation-items.sh check` over origin/main and `ENG-278-implementer-5.md`, without `--skip-hash` since no acceptance-test report exists. It printed no problem lines; it skipped `models/stale-body.json` as an unrecognized kind.
- REPO.md checklist: I applied Every diff, Engine prompts (renames only, no new steps), and Scripts (usage header against parsing, no git commands, `gh` found on `PATH` as before, the destructive `os.remove` is unchanged).
- No UI: `commands.preview` is empty and no browser UI changed, so no inspection ran. The LSP tool is not available.
- No acceptance or model tests were run (gate rule). Criteria 1 and 7 rest on the implementer's recorded runs.

## Required fixes

- [ ] tests/acceptance/models/stale-body.json:170-176 - (text) In each of the seven `impossible` entries with `"input": "unsaved"`, replace the `why` value with exactly: "not modeled: from this state, unsaved adds an open unsaved line for PR 57 beside the state's own items, a world no state names; the script logs that line whatever else is open, since it checks only for an open unsaved line of PR 57, as unsaved-idle and unsaved-unsaved pin"
- [ ] tests/acceptance/test_stale_body_model.py:151 - Add a claim row to the implementer report's Mutation checks for the name's "next.py only" claim: `| claim tests/acceptance/test_stale_body_model.py:151 names next.py only | unsaved-idle pattern accepts next\.(py\|sh) (rejected alternative) | tests/acceptance/test_stale_body_model.py:156 |`, from a break run against the current test and model.

## Verdict
verdict: REQUEST_CHANGES
tip: 4c855f3650fef6c066eb97fe4d7923e7fca5b848
text-only: no
