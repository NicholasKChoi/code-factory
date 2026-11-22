# ENG-131 review 8

- Branch: `eng-131-pass-context-check`, tip `64cd9ef79f82baa3a62bffc4066c562e7779ecdd`, base `origin/main` (`b393358`). Full re-review after Rework 1 (bounced by review 6 at `7010149`). Risk high.
- Scratch: `review-eng-131-pass-context-check` (removed after this report).
- Since `7010149` only `tests/acceptance/test_pass_context.py` changed (`git diff 7010149..HEAD --stat`). The whole branch diff was read again.

## Verdict: APPROVE

## Blocking findings

None.

## Rework 1 Required fixes

- Three env setups for rejected names and argument errors: **landed**. `assert_usage_under_every_env` (`test_pass_context.py:61-75`) runs each argument set under four setups: the over-cap stream, both variables unset, cap `0` with the over-cap stream, and cap `120000` with a missing stream path. Each expects `(2, "")` with `usage` on stderr, and the marker must still read `old marker\n`. `test_argument_errors_exit_2_before_reading_env_or_stream` (4 forms) and `test_a_name_not_in_the_table_exits_2_and_never_reaches_the_cap_check` (14 names) both call it, so each test's name now matches what it checks.
- Mutation confirmation: **recorded** in implementer report 7. Moving the `case` below the `off` block failed 28 subtests with `(0,'off\n')`. A stream read before the unit check failed 14 with `(1,'')`. The same two breaks on the argument check failed 8 and 4 subtests. A marker write before the checks failed the marker assertion. The task checkout's pre and post records match. By my reading each break fails the row it names: the unset and cap-0 rows reach `off`, and the missing-stream row reaches the python read (exit 1).

## Spec gaps

None.

## Acceptance criteria

1. Case table (usage errors exit 2, invalid cap exits 2 with the stream unset, off rows read no stream, missing stream exits 1 with no stdout): **pass**. `UsageTest`, `OffTest` (missing-stream rows still print `off`), `StreamTest.test_unreadable_stream_exits_1_with_no_stdout`.
2. Every table unit gives `over`/3; a rejected name exits 2 with no `over` line and leaves the marker unchanged; a test fails on "no table" or on reading the env or stream first: **pass**. Rework 1 closed the ordering gap (above).
3. The prompt-call test runs every call with the env unset and requires `off`/0, after asserting at least one call: **pass**. `PromptCallTest` collects with `CALL`/`PROMPT_DIRS` from `test_allow_coverage.py`. Unit validation now comes before `off` and is pinned by criterion 2's unset rows, so a call with a bad unit or a placeholder fails.
4. Boundary `ok 119999 120000` / `over 120000 120000`, not strict: **pass**.
5. Only the last top-level event counts: **pass** (`top(200000), top(50000), sub_agent(300000)` gives `ok 50000`).
6. Sum of three fields, absent counts as 0, output excluded: **pass** (three rows, each with output 5000).
7. No top-level event gives `ok 0 <cap>`: **pass**.
8. A cut-off line or non-object line is skipped and earlier events kept: **pass** (`top(150000)` before each bad line, the expected value after).
9. Marker replaced on over, left on ok and off, unwritable marker still `over` + stderr + exit 3: **pass** (`MarkerTest`, and the `cap 0, over-cap stream` row of `OffTest`).
10. `allow.sh` prints and writes both base rules: **pass** (`AllowRuleTest`).
11. `test_allow_coverage.py` passes with unprefixed calls: **pass** by reading. All seven `manage.md:196-208` calls are `bash "${CLAUDE_PLUGIN_ROOT}/scripts/pass-context.sh" check <unit>`, covered by `Bash(bash $scripts/pass-context.sh *)` (`allow.sh:61`).
12. `manage.md` states the rule once, gated on `CODE_FACTORY_DRIVE_PASS=1`, and lists `context cap` as not a human-stop: **pass**. Files `manage.md:190-218` is the only statement. Its seven bullets match the header unit table (`pass-context.sh:5-13`), and its rejected points match `pass-context.sh:14-17`. Run log `:377` and Terminal conditions `:1037-1039` agree. A grep of `commands/`, `agents/`, `pipelines/`, `references/`, and `docs/` finds no other full list of how a drive pass ends, and no other base-group list.
13. `upgrade.md` (`:31,39,53`), `init.md:170`, and the guide's `LOOP` row (`:140`) name the scripts: **pass**.
14. `fixture.py:19-20` strips both env names: **pass**.
15. CHANGELOG entry: **pass**. Reread against the whole branch diff, every clause holds.
16. No INVARIANTS regressions: **pass**.

## Invariants touched

- Rules agree across agents: **holds** (criterion 12; the upgrade.md denied-call cost clause matches manage.md's "denied call: continue, one `issue:`").
- Merging stays gated: **holds**. Neither script opens, un-drafts, or merges a PR.
- Plugin paths stay portable: **holds**. Every call uses `${CLAUDE_PLUGIN_ROOT}/scripts/pass-context.sh`.
- State upgrades are never skipped: not touched. No REPO.md field, state file, or layout change.
- No owner answer is lost: not touched.

spec-checklist: Contracts (env and marker names match design C2/C3), Scope (no drive-loop.sh, no REPO.md field, no drive-cost.py), Naming, and Engine invariants all hold. No open question is answered with a constant.

## Linter

`commands.lint` via run.sh in the scratch: exit 0, no output (bash -n, py_compile, shellcheck -S warning).

## Review bot

There is no `reviewBot` block in REPO.md, so this step was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no browser UI.

## Conventions

- The script follows the exemplar `scripts/discovery.sh`: usage header, `set -euo pipefail`, python heredoc.
- The test follows `test_lock.py`: `ScratchCase`, table loops with `subTest`. The new helper removes the repeated setup and does not reimplement any fixture.
- No lint, comment-bar, or hygiene issues: no ticket ids or factory pointers appear in the shipped files.

## Non-blocking notes (carried from review 6, still open)

1. `scripts/pass-context.sh:69`: an assistant event with no `parent_tool_use_id` key counts as top-level, but the header says "a null `parent_tool_use_id`". Real streams always carry the key, so this has no effect today.
2. `tests/acceptance/test_pass_context.py:229` builds the expected rule paths from `os.path.join(PLUGIN_ROOT, ...)`, while its siblings use `os.path.realpath(PLUGIN_ROOT)`. Both give the same result in a non-symlinked checkout.
3. Design consequence: a `babysit` checkpoint that exits 3 leaves that PR's babysitting not resumed by a later drive pass. This is for ENG-133 or the M3 retro to weigh.

## Coverage

- Reviewed in full: the whole branch diff (`scripts/pass-context.sh`, `scripts/allow.sh`, `tests/acceptance/test_pass_context.py`, `tests/acceptance/fixture.py`, `commands/manage.md`, `commands/upgrade.md`, `commands/init.md`, `docs/guide.md`, `CHANGELOG.md`), plus `fixture.py` `Scratch.run` and the `CALL` regex in `test_allow_coverage.py`.
- Checked against: INVARIANTS.md, spec-checklist.md, LESSONS.md, CONTEXT.md, design M3 C2/C3 and the "manager cap checkpoint" rows, and the REPO.md Review checklist (Every diff, Engine prompts, Scripts; the destructive-step item does not apply because the only write is the marker overwrite).
- Not run, per review rules: acceptance tests. I judged coverage by reading the tests and implementer report 7's mutation record. There is no REVIEW.md, and LSP was not used.
