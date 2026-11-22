# ENG-131 review 6

- Branch: `eng-131-pass-context-check`, tip `701014947d27406d61deb3c60c1f5c2044580996`, base `origin/main` (`b393358`). Full review (first review), Risk high.
- Scratch: `review-eng-131-pass-context-check` (removed after this report).

## Verdict: REQUEST CHANGES

## Blocking findings

1. `tests/acceptance/test_pass_context.py:63-92` - test - `test_argument_errors_exit_2_before_reading_env_or_stream` and `test_a_name_not_in_the_table_exits_2_and_never_reaches_the_cap_check` claim the unit and argument checks run before the env and the stream are read, but every row runs with the env set (`stream=path, cap=CAP`) and an existing over-cap stream. With that env, the script reaches the `case` whatever the order, so the assertions cannot tell "rejected first" from "rejected after the env and stream were read". Criterion 2 says "A test fails if the script ... reads the env or stream before rejecting the unit", and Scope item 1 says "The env is not read ... whatever the env holds". No test meets either. It also matters for the prompt-call test (criterion 3). That test runs each prompt call with both variables unset, so it catches a bad unit only while unit validation comes before the `off` branch, and nothing pins that order.
   - Break that survives today: in `scripts/pass-context.sh`, move the `case $2 in ... esac` block (lines 42-45) below the `off` block (lines 49-53). `check simplify` with both variables unset then prints `off` and exits 0. Every current row still passes: env set and a valid cap mean the `off` branch is skipped, so the `case` still exits 2.
   - Direction: add rows, in the existing rejected-name and argument-error loops or one table over env shapes, that run each rejected name (`simplify`, `rebase`, `<unit>`) and each argument-error form under these env shapes:
     - (a) both variables unset;
     - (b) cap `0` with the over-cap stream;
     - (c) cap `120000` and a stream path that does not exist.
     Each row expects `(2, "")`, `usage` in stderr, and (for b) the marker still holding `old marker\n`. The current script gives `(2, "")` in all three shapes. Precondition: the env shape must reach the `off` branch (a, b) or the stream read (c) before any unit check. The values under the break above: (a) and (b) go from `(2, "")` to `(0, "off\n")`. Under a second break that does the stream read before the `case`, (c) goes from `(2, "")` to `(1, "")`.

## Spec gaps

None.

## Acceptance criteria

- Criterion 1 (case table: usage errors, invalid cap, off rows with no stream read, missing stream exit 1): **pass** for the cases listed. The test name's "before reading env" claim is finding 1.
- Criterion 2 (every table unit -> `over`/3; rejected names -> 2, no `over`, marker unchanged; fails on no table or on env/stream read first): **fail**. The "no table" alternative is covered (implementer mutation `*) ;;`), but "reads the env or stream before rejecting the unit" is not (finding 1).
- Criterion 3 (prompt-call test runs every call with env unset, `off`/0, asserts at least one): **pass** at this tip. `PromptCallTest` collects the calls with `CALL` from `test_allow_coverage.py` and runs all 7 manage.md calls. The implementer's mutations `check <unit>` and `check rebase` failed it. Its power rests on the ordering in finding 1.
- Criterion 4 (boundary `ok 119999 120000` / `over 120000 120000`, comparison not strict): **pass** (`test_the_comparison_is_inclusive_at_the_cap`; the `<=` mutation failed it).
- Criterion 5 (last top-level event only, not peak, not sub-agent): **pass** (`top(200000), top(50000), sub_agent(300000)` -> `ok 50000`).
- Criterion 6 (sum of three input fields, absent = 0, output excluded): **pass** (three rows, each missing one field, output 5000).
- Criterion 7 (no top-level event -> `ok 0 <cap>`): **pass** (system, user-with-usage, and sub-agent events).
- Criterion 8 (cut-off last line and non-object line skipped, events before kept): **pass**. Each row puts `top(150000)` before the bad line and the expected value after it, so both `break` and peak readings fail.
- Criterion 9 (marker replaced on over; untouched on ok/off; unwritable marker still `over`, stderr, exit 3): **pass** (`MarkerTest` and the `cap 0, over-cap stream` row of `OffTest`).
- Criterion 10 (`allow.sh` prints and writes both rules): **pass** (`AllowRuleTest`). See note 2.
- Criterion 11 (`test_allow_coverage.py` passes with unprefixed manage.md calls): **pass** by reading. All seven calls are `bash "${CLAUDE_PLUGIN_ROOT}/scripts/pass-context.sh" check <unit>` with no prefix, and the base rule `Bash(bash $scripts/pass-context.sh *)` covers them. The implementer's run recorded OK, and the `timeout 30` prefix mutation failed it.
- Criterion 12 (manage.md states the rule once, gated on `CODE_FACTORY_DRIVE_PASS=1`, `context cap` terminal condition as not a human-stop; placement matches the header): **pass**.
  - Files `manage.md:190-218` is the only statement. Its seven bullets match the header unit table (`pass-context.sh:5-13`) one to one, and the rejected points match `pass-context.sh:14-17`.
  - Terminal conditions `manage.md:1037-1039` and Run log `manage.md:377` say the same.
  - No other statement in `commands/`, `agents/`, `pipelines/`, `references/`, or `docs/` lists every way a drive pass ends. `pipelines/debug.md:18` and `docs/guide.md:422-437` cover only one ending or the loop, and ENG-133 owns the loop.
- Criterion 13 (upgrade.md, init.md list both scripts; guide `LOOP` row names `pass-context.sh`): **pass** (`upgrade.md:31,39,53`, `init.md:170`, `guide.md:140`). No other base-group list exists (grep for `simplify-proof` in the docs and prompt dirs).
- Criterion 14 (`fixture.py` strips both env names): **pass** (`fixture.py:19-20`; the implementer's mutation record shows each removal failing an unset row).
- Criterion 15 (CHANGELOG entry): **pass**. Each clause holds against the branch diff.
- Criterion 16 (no INVARIANTS regressions): **pass** (below).

## Invariants touched

- Rules agree across agents: **holds**. The checkpoint rule is stated once, and Terminal conditions, Run log, the upgrade.md Permissions lists and cost clause, and the init.md base bullet all agree with it and with `allow.sh`. The upgrade.md denied-call clause matches manage.md's "denied call: continue, one `issue:`".
- Merging stays gated: **holds**. Neither script opens, un-drafts, or merges a PR.
- Plugin paths stay portable: **holds**. Every call is `${CLAUDE_PLUGIN_ROOT}/scripts/pass-context.sh`.
- State upgrades: not touched (no REPO.md field, state file, or layout change). No migration is needed.

## Linter

`commands.lint` (bash -n, py_compile, shellcheck -S warning) via run.sh: exit 0, no output.

## Review bot

No `reviewBot` block in REPO.md; skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no browser UI.

## Non-blocking notes

1. `scripts/pass-context.sh:69`: `event.get("parent_tool_use_id") is not None` counts an assistant event with no `parent_tool_use_id` key as top-level. The header says "a null `parent_tool_use_id`". Real streams always carry the key, so the effect is nil today. Choosing `"parent_tool_use_id" in event and ... is None` would make the header literal.
2. `tests/acceptance/test_pass_context.py:231`: expected rules are built from `os.path.join(PLUGIN_ROOT, "scripts")`. `allow.sh:35` uses `cd ... && pwd` (logical path), and the sibling tests build theirs from `os.path.realpath(PLUGIN_ROOT)` (`test_upgrade_plan.py:168`, `test_checks_evidence.py:198`, `test_merge_message.py:415`). Behavior is the same in a non-symlinked checkout. The siblings also assert the header's "Always allowed" names the script; this test does not, and the ticket does not require it.
3. Design consequence, not a code defect: a `babysit` checkpoint that exits 3 ends the pass with a red PR's babysitting not resumed. A later drive-loop pass does not restart babysitting for an existing `in_review` PR (only the Open-PR pass at retro reads open PRs). So "every row keeping its current status for the next pass to resume" holds for the row's status but not for its babysitting. The ticket and design place the unit there deliberately; leave it for ENG-133 or the M3 retro to weigh.
4. `manage.md:211-212`: the parenthetical "(each routes a push, a babysitter FIXED, or a merge whose open PRs are not yet rebased)" reads as if the Rebases step routes the push, when the push's routing is what runs Rebases. It is accurate on a close read, and the script header (`pass-context.sh:16`) says the same.

## Coverage

- Reviewed in full:
  - `scripts/pass-context.sh`, `scripts/allow.sh` (diff and header), `tests/acceptance/test_pass_context.py`, `tests/acceptance/fixture.py` diff;
  - `commands/manage.md`: Files, Run log, Final summary, Mode `run`, Mode `drive` with Terminal conditions, Handoffs and Open-PR pass, Mode `babysit`;
  - the `commands/upgrade.md`, `commands/init.md`, `docs/guide.md`, and `CHANGELOG.md` diffs.
- Checked against:
  - design M3 C2, C3 and the Behavior rules rows; INVARIANTS.md, spec-checklist.md, LESSONS.md, CONTEXT.md;
  - REPO.md Review checklist (Every diff, Engine prompts, Scripts): no REPO.md field change, no migration needed, CHANGELOG present, `${CLAUDE_PLUGIN_ROOT}` paths, a headless pass needs only the base rule. The Scripts destructive-step item does not apply: the only write is the marker overwrite.
  - siblings: `scripts/discovery.sh` and the `usage()` helpers in `checks-evidence.sh` and `stale-body.sh`; the allow-rule tests in `test_upgrade_plan.py`, `test_checks_evidence.py`, `test_merge_message.py`, and `test_checkout.py` (none pins the whole rule list).
- Not run, per review rules: acceptance tests. Coverage was judged by reading the tests and the implementer's mutation record (report 5).
- No REVIEW.md at the repo root. LSP not used.
