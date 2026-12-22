# ENG-305 review 10

- Ticket: ENG-305, port question-bot.sh to question-bot.py, with its model and the systemd unit rewrite (risk high, after Re-spec 2)
- Branch: `eng-305-port-question-bot`, tip `9b389c83ace1a3f70a46b667a89561cf89ad832f`
- Base: `origin/main` at merge-base `c4a1099` (also the model's `origin.commit`). `origin/main` has moved on to `0e8336a`, so the branch needs a rebase before merge. I reviewed the branch's own diff (`git diff origin/main...HEAD`, 22 files).
- Mode: a full review, not delta mode. No approved tip was passed, and the last review (`ENG-305-review-6.md`, NEEDS_SPEC at `fe0d2a9`) approved nothing. The Re-spec 2 delta `fe0d2a9..9b389c8` (6 files) got a line-by-line read. For the code and tests review-6 already read in full, I re-read `scripts/question-bot.py` in full against the base `.sh` and re-checked every acceptance criterion at the tip.
- Implementer record: `ENG-305-implementer-5.md` and `ENG-305-implementer-9.md`. No acceptance-test report of this ticket exists, so I passed no `--skip-hash` and no `--skip-item`.

## Blocking findings

None.

## Acceptance criteria

| # | criterion | verdict | evidence |
|---|---|---|---|
| 1 | `load_model` accepts the model; the model test passes on both impls | pass (load), passing per the record | I ran `load_model('models/question-bot.json')`: 107 transitions, no `ModelError`. Implementer-9 records 214 cases (107 x `sh`, `py`) passing at `afb2a48`, and the model files are unchanged at the tip. I did not run the model test (review rule). |
| 2 | (respec 2) a transition for each listed case | pass | Review-6 found one gap, the bare `start` on an empty registry. It is now `no-boards-start-bare`: exit 1, the no-boards line on stderr, stdout `[]`. `start-bare` also has transitions from `idle`, `running`, `running-only`, and `no-settings`, and an `impossible` entry from each of the five unit states, so the model is total. `idle-lost-lock` goes to `running`, whose `is_running` now requires `records_name_the_holder`: `bot.pid` names a live wrapper, and `bot.signature` equals the signature of the boards on that wrapper's command line. Implementer-9's model mutations show the loser writing either record fails `test_py_idle_lost_lock`, and the bare-start exit 0 and stdout breaks fail `test_py_no_boards_start_bare`. Review-6 verified the other cases. Exits 0, 1, 4, and 5 each occur. |
| 3 | the four systemd rows, and the `--respect-manual` skip | pass | `test_question_bot_unit.py:65,90,103,126,134`. The PATH assertion at `:79` now expects the stale unit's `/usr/bin:/bin`, as Re-spec 2 requires. The test env's PATH starts with the scratch `bin` that holds the systemctl stub, so it always differs from `/usr/bin:/bin`. |
| 4 | (respec 2) the rewrite runs on every start path, in the unit too | pass | (a) `:213`: in the unit with a mismatched bot, the unit is rewritten to `question-bot.py run`, there is one reload and no restart, the exit is 1 with the `systemctl --user restart` message, and `bot.pid` and the bot are unchanged. `:146` covers the in-unit start with no bot. Adding `if in_unit(): return` fails `:150` and `:222`. (b) `:152` forget. (c) `:166` running and matching. |
| 5 | (respec 1) the three no-bot exits come before the rewrite | pass | `:179` has one subtest per exit. `start()` calls `rewrite_stale_unit()` at `scripts/question-bot.py:427`, after `boards_list` and the `--only` refusal. |
| 6 | (respec 2) a symlinked plugin path is rewritten; the foreign path is not | pass | `:229`. The text-compare break (`token == STALE_SCRIPT`) fails `:211` (called from `:233`) and leaves `StaleUnitRows` passing. The foreign-path subtest at `:103` still holds under `realpath`. |
| 7 | (respec 2) the rewrite keeps the stale unit's PATH | pass | `:79` (the invoking-PATH break fails it). `:236` covers the fallback for a unit with no PATH line. |
| 8 | (respec 2) a failed reload restores the unit and the next start retries | pass | `:244` checks: exit 1, the stderr line, byte-identical bytes, no `start`/`restart` call, no bot, and a working second start rewrites and reloads. Deleting the restore fails `:250`, and an attempt-once marker fails `:256`. |
| 9 | (respec 1) `run` keeps `bot.lock` across exec | pass | `test_question_bot_wrapper.py:94` (unchanged; implementer-5 record) |
| 10 | (respec 2) after the wrapper alone is killed, the lock is held and no second bot starts | pass | `:106`, which now uses `require_gone(wrapper)` before `status`, and `OrphanedBot` at `:338`, which counts bot processes after a further start. Dropping `pass_fds` fails `:345`. |
| 11 | (respec 2) the wrapper logs each bot exit and keeps running; 127 and 126 | pass | `:121` (existing). `LaunchErrors` at `:349` has `missing` (127) and `not executable` (126) subtests that assert the log line, the wrapper alive, and the lock held. The `.sh` loop matches: the shell gives 127 or 126 and loops. |
| 12 | captured pipes return; the wrapper runs in its own session | pass | `:131` (unchanged) |
| 13 | `stop` sends TERM to the whole group; the records are gone | pass | `:155` (unchanged); `stop()` at `scripts/question-bot.py:176-195` |
| 14 | a `.sh`-started bot is recognised, replaced, and stopped | pass | `:199,206,218` (unchanged). The signature inputs, order, and format at `:258-262` match the base `boards_list`. |
| 15 | the state dir is under `XDG_STATE_HOME`, empty means unset, and it does not depend on TMPDIR | pass | `:225,239` (unchanged) |
| 16 | messages name the `.py`; usage equals the docstring; the `status` lines | pass | I extracted the base `.sh` header with its own awk usage program, renamed `.sh` to `.py`, and compared it with `ast.get_docstring` of `question-bot.py`: equal. The new stderr line and the stale-unit `normal-shell:` text name the removed `.sh` only as the stale file, which is accurate. |
| 17 | `script_cmd` resolves to the `.py`; no `.sh` exists | pass | `test_question_bot_wrapper.py` `Resolution` |
| 18 | `test_allow_coverage.py` passes on the `.py` lines | pass | 20 OK in the lint run |
| 19 | the control reply prints `question-bot.py start <board>` | pass | `test_control.py`; only the literals changed (unchanged since review-6) |
| 20 | the existing `test_question_bot_*` cases are unchanged apart from the shim and the usage comparison | pass | The delta touches no base test file. Review-6 checked the branch-wide edits of the five files. |
| 21 | model teardown kills the groups; dropping the group kill fails a test | pass | `kill_bots`. Implementer-9 re-ran the break: `test_py_idle_start` fails at the teardown `self.fail` (`:119` at the tip). |
| 22 | no prompt, doc, or script names `question-bot.sh` as a call target; the docstring matches | pass | A grep of `agents/ commands/ pipelines/ references/ docs/ scripts/ hooks/ bot/ README.md templates/` hits only `scripts/question-bot.py`, which names the `.sh` as the stale file it detects (`STALE_SCRIPT`, two docstrings, the exit-4 message), not as a call target. Docstring: see row 16. |
| 23 | `commands.lint`, `test_load_budget.py`, and `test_allow_coverage.py` pass | pass | `commands.lint` through `run.sh` in the scratch: exit 0 (allow coverage 20 OK, load budget 8 OK, migration-check clean) |
| 24 | no INVARIANTS.md regressions | pass | see below |

## Invariants touched

- **No owner answer is lost** (`bot/**`; the script starts and stops the bot): holds.
  - `stop` still sends SIGTERM to the recorded wrapper's group, falling back to the pid.
  - The wrapper now keeps the lock through a launch error (`WRAPPER`, `:93-100`) instead of exiting.
  - An in-unit start rewrites and reloads, but restarts nothing: `service()` and the `unit` test still exclude `INVOCATION_ID`, and the in-unit mismatch exit 1 is unchanged.
  - `bot/run.py` carries comment changes only.
- **Rules agree across agents**: holds. No prompt changed in the delta. Every call line uses `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/question-bot.py"` (review-6).
- **Plugin paths stay portable**: holds.
- **State upgrades are never skipped**: holds. No REPO.md field, state format, or layout changed, and no migration is touched.
- **Merging stays gated**: holds (no `gh` call).

## Contract checks

- **spec-checklist**:
  - Names match the M7 design.
  - Nothing out of scope is implemented: no `allow.py`, `hooks/register.ts`, migration, `bot/` behavior, or wrapper delay override.
  - No invented constant answers an open question.
- **Design rows 217-220**:
  - The rewrite now runs "at every mode start", inside the unit included, which resolves review-6's spec gap.
  - It passes the stale unit's PATH into the shared `write_unit(path)`, per Re-spec 2.
- **Pre-existing test edits**: the three edits implementer-9 lists are all branch tests. `:79` and `:146` follow Scope's "a test on the branch that asserts ... gets the new expected value", and `:112`'s `require_gone` follows criterion 10. No base test changed in the delta.
- **Mutation record**:
  - `mutation-items.sh check <task checkout> origin/main ENG-305-implementer-5.md ENG-305-implementer-9.md` exited 0 and printed only `skipped tests/acceptance/models/question-bot.json: unrecognized test file kind`. That is the model JSON, which has no assertion lines; its transitions are covered by implementer-9's Model mutations.
  - So every item has an item row and the hash is current.
  - I read the claim rows of every new or renamed test name (`:146`, `:213`, `:229`, `:236`, `:244`, `w:338`, `w:349`). Each claim has a row whose failing line asserts that claim, and the stated choices are broken with the rejected alternative (text compare, invoking PATH, rewritten file left in place, wrapper exits on a launch error, no in-unit rewrite).
  - `9b389c8` only moves the new tests below the existing ones, so implementer-5's rows for unchanged lines stay valid.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so I skipped Section 3. There is no `REVIEW.md`.

## Non-blocking notes

- `tests/acceptance/test_question_bot_wrapper.py:361`: the realistic break here is a wrapper that dies on the launch exception. It writes no log line, so the test fails deterministically at `:360`. A wrapper that logs the line and then exits at once could, in a sub-millisecond window, still look alive when the poll first sees the line. Re-checking `alive(wrapper)` after a short wait would close that window. I did not reproduce it.
- `scripts/question-bot.py:392-398`: the restore covers only a failed `daemon-reload`. Suppose `write_unit` itself raises mid-write (disk full, a read-only `~/.config`). The unit is then left truncated, `stale_unit` no longer matches it, and no later start repairs it. I could not reach this with a production input.
- `scripts/question-bot.py:391`: the kept PATH is decoded with `errors="replace"`, so a non-UTF-8 byte in the owner's PATH would come back as U+FFFD. This is unlikely in practice.
- The earlier `[follow-up ENG-305]` quirks (two-line `status` `inactive`/`unknown`, the empty registry rewritten as one blank line, an unterminated last registry line) and review-6's `start --bogus` stderr difference still go to BACKLOG.md, as the Behavior rules say.

## Coverage

- **Read in full**:
  - `scripts/question-bot.py`, against the base `scripts/question-bot.sh`.
  - The Re-spec 2 delta of `botfakes.py`, `models/question-bot.json`, `test_question_bot_model.py`, `test_question_bot_unit.py`, and `test_question_bot_wrapper.py`.
  - The helpers those tests use (`UnitCase`, `ServiceCase`, `BotCase`, `wait_for`, `alive`).
  - The ticket, review-6, and implementer-9; the M7 design rows 217-220, 238, and 239.
- **Ran**:
  - `commands.lint` (exit 0).
  - `load_model`.
  - `mutation-items.sh check`.
  - The header/docstring equality check.
  - The `question-bot.sh` grep.
- **Not run**: any acceptance or model test (review rule). No UI inspection: `commands.preview` is empty and the diff has no browser UI.
- **REPO.md Review checklist**: I applied Every diff, Scripts, Bot, and Engine prompts.
  - The prompts are unchanged since review-6.
  - The one destructive write, the unit overwrite, is gated on three outcomes, and each fails closed:
    - `stale_unit` returns None on a read error.
    - `reachable()` failing exits 4 with nothing written.
    - A failed `daemon-reload` restores the old bytes and exits 1.
  - Every child is started by an absolute interpreter or a PATH lookup, never `bash -c`.

## Verdict
verdict: APPROVE
tip: 9b389c83ace1a3f70a46b667a89561cf89ad832f
