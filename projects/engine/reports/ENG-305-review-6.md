# ENG-305 review 6

- Ticket: ENG-305, port question-bot.sh to question-bot.py, with its model and the systemd unit rewrite (risk high)
- Branch: `eng-305-port-question-bot`, tip `fe0d2a94f2c5054fddc9656291e110d00128f72f`
- Base: `origin/main` at `c4a1099df1b306d8d2d0c2dd2762187f0e46f759`, which is also the merge-base and the model's `origin.commit`
- Mode: first review, full diff (`git diff origin/main...HEAD`, 22 files). Scratch: `review-eng-305-port-question-bot`.
- Implementer record: `ENG-305-implementer-5.md`, the only implementer report. No acceptance-test report of this ticket exists, so I passed no `--skip-hash` and no `--skip-item`.

## Blocking findings

1. `tests/acceptance/models/question-bot.json` (inputs, and the `no-boards` transitions) - contract/test - Criterion 2 requires a model transition for "`start` ... without boards ... (exit 1)". The model has no `start` input without a board argument. Every `start*` input passes a board, so `no-boards-start` registers B and exits 0 (`started`). The forget path that would run a bare `start` (`no-boards forget-left`) is listed as `impossible`. So no `start` transition reaches the `no boards registered; pass a QUESTIONS.md path` exit at `scripts/question-bot.py:248-250`. The only checks of that exit are the `.py`-only subtest in `test_question_bot_unit.py` (`ExitsBeforeTheRewrite`, "no registered boards") and the `install` and `run` transitions, which reach `boards_list` by other routes. A `.py` whose plain `start` on an empty registry differs from the `.sh` passes the model, which breaks criterion 1's "diverges on any transition fails". Direction: add an input such as `start-bare` (`start` with no argument). Add a transition `no-boards-start-bare` with exit 1, stderr `^no boards registered; pass a QUESTIONS\.md path$`, stdout `[]`, to `=`. Cover the other nine states for that input with transitions (for example, `idle` starts the registered board) or with `impossible` entries, as totality requires. The test this adds fails on this break: at `scripts/question-bot.py:250`, replace `sys.exit(1)` with `return [], ""`, or print the message to stdout. Precondition: the `no-boards` builder leaves the registry empty (`is_no_boards` asserts `registry` is false), so the bare start cannot pick up a board. Before the fix, no transition runs this path. After it, the `.sh` and the unbroken `.py` exit 1 with that stderr line, and the broken `.py` fails the transition. `criterion: new:` is not needed, since criterion 2 already names the case.

## Acceptance criteria

| # | criterion | verdict | evidence |
|---|---|---|---|
| 1 | `load_model` accepts the model; the model test passes on both impls | pass (load), passing per the record | I ran `load_model` on `models/question-bot.json`: 102 transitions, no `ModelError`. The implementer's run shows 204 cases passing (102 x `sh`, `py`), and commit `a6ccb2b` shows 102 passing on the live `.sh` before the `.py` existed. I did not run the model test (review runs no acceptance tests). |
| 2 | the model has a transition for each listed case | **fail** | Every listed case has a transition except "`start` without boards (exit 1)". See finding 1. The others: idle-start, running-start, running-start-other, start-only, manual, running-only-respect, no-settings-start, missing-board, bad-start/no-args, idle-never-login, idle-lost-lock, unit-unreachable-start (4), unit-enabled-start, unit-disabled-start-other (own copy), unit-bot-start-other (5), unit-query-fails-start-other (1), unit-*-in-unit (1), stop, status, forget, forget-left, install (0, and 1 on unit-unreachable), uninstall with and without a unit, run (0, and 1 while held). Exits 0, 1, 4, and 5 each occur. |
| 3 | four systemd rows, `--respect-manual` skip | pass | `test_question_bot_unit.py:65,90,103,126,134`. The foreign-path subtest is broken by the "any `.sh` mention" mutation (record row `:60 (called from line 121)`). |
| 4 | (respec 1) rewrite on every start path, in-unit untouched | pass against the ticket | `:146,152,166`. See Spec gaps for the in-unit case itself. |
| 5 | (respec 1) the three no-bot exits come before the rewrite | pass | `:179`, with one subtest per exit and one break per exit in the record. |
| 6 | (respec 1) `run` keeps `bot.lock` across exec | pass | `test_question_bot_wrapper.py:94`. Dropping `os.set_inheritable` fails `:101`. |
| 7 | (respec 1) a killed wrapper's bot keeps the lock; no second bot | pass | `:106`. Dropping `pass_fds` fails `:114`. The further `start` prints `running`, not `started`. |
| 8 | the wrapper logs the bot's exit and keeps running | pass | `:121`, breaks at `:126` and `:129` |
| 9 | captured pipes return; wrapper in its own session | pass | `:131`, breaks at `:142`, `:149`, `:150` |
| 10 | `stop` signals the whole group with TERM; records gone | pass | `:155`. The `os.kill` break fails `:167` and the SIGKILL break fails `:168`. |
| 11 | a `.sh`-started bot is recognised, replaced, and stopped | pass | `:199,206,218`. A reordered signature fails `:202`. |
| 12 | state dir under XDG_STATE_HOME; empty means unset; TMPDIR-independent | pass | `:225,239` |
| 13 | messages name the `.py`; usage equals the docstring; status lines | pass | `:261,298,309`; `test_question_bot_service.py:242`. I also compared the docstring with the base `.sh` header, renamed with `sed`: equal. |
| 14 | `script_cmd` resolves to the `.py`; no `.sh` | pass | `:320` |
| 15 | `test_allow_coverage.py` passes on the `.py` lines | pass | ran it in lint: 20 OK |
| 16 | control reply prints `question-bot.py start <board>` | pass | `test_control.py` 216/279/285/344/446. Only the literals changed. |
| 17 | existing `test_question_bot_*` cases unchanged apart from the shim and usage | pass | The diff edits only the lost-lock shim (`shim_uv`, which uses the same mechanism as the model's `lost-lock`), the usage comparison, and helpers moved to `botfakes.py`. Assertions are unchanged. |
| 18 | model teardown kills the groups; dropping the group kill fails a test | pass | `kill_bots` (`test_question_bot_model.py:109-118`). The record shows the break failing `test_py_idle_start` at `:118`. |
| 19 | no prompt, doc, or script names `question-bot.sh`; the docstring matches the base header | pass | I grepped `agents/ commands/ pipelines/ references/ docs/ scripts/ hooks/ bot/ README.md templates/`: no hit. The docstring matches (row 13). |
| 20 | `commands.lint`, `test_load_budget.py`, `test_allow_coverage.py` pass | pass | `commands.lint` through `run.sh` exited 0 |
| 21 | no INVARIANTS.md regressions | pass | see below |

## Invariants touched

- **No owner answer is lost**: holds for the code as written.
  - The only `bot/run.py` changes are two comments.
  - `stop` sends SIGTERM to the recorded wrapper's group (falling back to its pid) and waits for the lock (`scripts/question-bot.py:169-188`).
  - The wrapper is started with `start_new_session=True`, stdin `/dev/null`, and the log as its output; it inherits no caller pipe, and the bot child gets the lock fd through `pass_fds`.
  - The in-unit gap under Spec gaps is where this invariant is exposed after the merge.
- **Rules agree across agents**: holds. Every call line (`drive.md`, `file.md`, `questions.md` x2) uses `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/question-bot.py"`. The `upgrade.md` cost line is updated, and its rule sentences at lines 41-42 already said `question-bot` without the `.sh`.
- **Plugin paths stay portable**: holds (`${CLAUDE_PLUGIN_ROOT}` kept).
- **State upgrades are never skipped**: holds. No REPO.md field, state file format, or layout change, and no migration edited.
- **Merging stays gated**: holds (no `gh` call).

## Contract checks

- **spec-checklist**:
  - Names follow the design: `scripts/question-bot.py`, `models/question-bot.json`, `test_question_bot_model.py`, kind `loop`, exits `[0,1,4,5]`.
  - Nothing out of scope is implemented. `allow.py`, `hooks/register.ts`, and migrations are untouched.
  - No open question is answered with an invented constant.
  - Prompt call lines keep the Plugin script calls shape.
- **Port ordering** (design Behavior rules): `a6ccb2b` adds only the model, its test, and `botfakes.py`; `e47625b` adds the `.py`, switches the callers, and deletes the `.sh`. `origin.commit` equals the PR base.
- **Pre-existing test edits** are each covered by a Scope 5 rule:
  - `test_allow_coverage.py:test_pinned_shapes_hold_in_both_interpreters`: the `.sh` assertion can no longer hold once `allow.py` stops emitting the `bash` rule for a missing `.sh`. It is now a `.py`-only assertion, under "any other test ... gets the same rule".
  - `test_plugin_callers.py`: the same rule.
- **Mutation record**: `mutation-items.sh check <task checkout> origin/main ENG-305-implementer-5.md` printed nothing (exit 0), so the hash is current. I read each test item's claim rows against its name:
  - Every claim has a row, and each failing line is an assertion of that claim.
  - The subtest rows cite the shared `assert_untouched` / `assert_names_the_py` line with the subtest named, which is the item's own check.
  - The `fe0d2a9` docstring-only commit after the breaks touches no line a break names.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so I skipped Section 3. There is no `REVIEW.md`.

## Non-blocking notes

- `scripts/question-bot.py:340`: a rewrite triggered from a session writes that session's `PATH` into `Environment="PATH=..."`, replacing the PATH the owner's installing shell put there. That follows from the ticket's "share one function". A Claude Code session's PATH is normally the owner's, but carrying over the old unit's `Environment=` line would keep what the owner chose.
- `scripts/question-bot.py:360`: `stale_unit` compares the `ExecStart` token with `<ROOT>/scripts/question-bot.sh` as text. Suppose `install-service` was run through a different spelling of the plugin path than the `${CLAUDE_PLUGIN_ROOT}` the manager uses (a symlinked root, or a relative `scripts/question-bot.sh install-service` from another path to the same dir). The unit is then classed as foreign and left to die on its next restart. Comparing `realpath` of the token's directory with `realpath(ROOT/scripts)` would close this. I did not reproduce it on this machine.
- `scripts/question-bot.py:371-372`: if `daemon-reload` fails after `write_unit()`, the next `start` sees a non-stale file and never reloads, so systemd keeps the old `ExecStart` until something reloads.
- `scripts/question-bot.py:91` (WRAPPER): when the venv python is missing, `subprocess.call` raises and the wrapper exits (the lock frees), where the `.sh` loop logged `exited with 127` forever while holding the lock. The difference is benign (the next `start` recovers), but it is not modeled.
- `tests/acceptance/test_question_bot_wrapper.py:112`: the result of `wait_for(lambda: not alive(wrapper))` is not asserted. A wrapper that outlived the SIGKILL would make the next status check pass for the wrong reason.
- Model `idle-lost-lock` goes to `running`, whose predicate does not read `bot.pid` or `bot.signature`, so "winner's records kept" is pinned only by `LostLockCase` in `test_question_bot_stale.py`, not by the model.
- `start --bogus`: the `.sh` passed it to `realpath` as an option (`unrecognized option`, exit 1). The `.py` prints `no such board: <cwd>/--bogus` (exit 1). Same exit, different stderr; not modeled.
- The implementer's three `[follow-up ENG-305]` quirks (status `inactive`/`unknown` on two lines, the empty registry rewritten as one blank line, an unterminated last registry line) are for BACKLOG.md, as the Behavior rules say.

## Coverage

- **Read in full**:
  - Code: `scripts/question-bot.py` against the base `scripts/question-bot.sh`, line by line.
  - Tests: `tests/acceptance/botfakes.py`, `test_question_bot_unit.py`, `test_question_bot_wrapper.py`, `test_question_bot_model.py`, and the model JSON (all 102 transitions and 42 `impossible` entries).
  - The diffs of every edited test file, the prompts, `docs/guide.md`, `scripts/control.py`, and `bot/run.py`.
- **Checked**:
  - `allow.py` (it emits `.py` rules whether or not the file exists).
  - `bot/run.py` launches (the environment is inherited, `INVOCATION_ID` included).
  - The design (M7 contracts, the unit rows 217-220, the loop-kind and teardown rows), spec-gate-2, and ticket-3.
- **Ran**:
  - `commands.lint` (exit 0).
  - `load_model`.
  - `mutation-items.sh check`.
  - The docstring/header equality check.
- **Not run**: any acceptance or model test (review rule). The UI inspection did not run: `commands.preview` is empty and the diff has no browser UI.
- **REPO.md Review checklist**: I applied Every diff, Engine prompts, Scripts, and Bot. No `REPO.md` field or format changed. Every call line traces to the manager's Bot step or to the drive/file commands. Children are started by absolute interpreter or a PATH lookup, never `bash -c`. The one destructive write, the unit overwrite, is decided by `stale_unit`, which returns False on any read error.

## Spec gaps

- Scope 4 and criterion 4(a) (`INVOCATION_ID` start never rewrites) leave the systemd deployment's commonest start unrepaired. The design row (M7 line 217) says the rewrite runs "at every mode start". The ticket excludes starts with `INVOCATION_ID` set, which `scripts/question-bot.py:364` implements. But the bot passes its environment to the drive loops it starts (`bot/run.py:119`, no `env=`), so every manage pass those loops run sees `INVOCATION_ID`. Traced after this merge, on an owner whose installed unit runs `/bin/bash <root>/scripts/question-bot.sh run`:
  1. A bot-started pass runs `start --respect-manual`, and `rewrite_stale_unit` returns at `in_unit()`.
  2. The running bot's signature no longer matches, because this diff changes `bot/run.py` and so the `HEAD:bot` tree id.
  3. `start` exits 1 at `:432-435` with "to replace the bot run: systemctl --user restart code-factory-bot.service". This is the same restart the ticket already rejects for the unreachable case because it "would fail on the dead ExecStart".
  4. An owner who follows it, or any later restart of the unit (Restart=always), runs the deleted script. The service stays down until the owner starts a mode interactively.

  The spec must decide whether a start inside the unit rewrites a stale unit and runs `daemon-reload`. systemctl is reachable there, and the rewrite restarts nothing, so the `.sh`'s "must not restart itself" reason does not apply. If it does not rewrite, the spec must say what the in-unit mismatch message tells the owner to run while the unit is stale. Decided by the ticket stage, aligning criterion 4(a) with the design row that already says "every mode start"; no new owner input is needed unless the ticket departs from that row.

## Verdict
verdict: NEEDS_SPEC
tip: fe0d2a94f2c5054fddc9656291e110d00128f72f
