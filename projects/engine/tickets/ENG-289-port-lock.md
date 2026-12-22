# ENG-289: Port lock.sh to lock.py

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: high
- **Invariants**: Merging stays gated; No owner answer is lost; Rules agree across agents; Plugin paths stay portable; State upgrades are never skipped (templates/ is searched for `lock.sh` mentions only; no migration or state format changes)
- **Unverified assumptions**: Python `fcntl.flock` and the `flock` command both call flock(2) on the open file, so an exclusive hold by either blocks the other (tests hold the mutex through the archived `lock.sh` and through a direct flock, which exercises this for real); the `sha1` of the realpath that `hashlib` gives equals the `sha1sum` of the same string, so lock and yield file names match those the old script and `drive-loop.sh`/`bot/intake.py` use (a test compares the names against the archived script's); `git archive` history at the model's `origin.commit` is available in CI (`fetch-depth: 0`, ENG-264)
- **LOC estimate**: 300 (`scripts/lock.py`: the wait loop, yield file, lane handling, and the Python heredoc as the module body; shell callers' call lines and message text about 10; docs and comments about 20; models, tests, and the `lock.sh` deletion excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268, ENG-269
- **On merge**: none
- **Source**: M7.1, M7.2, M7.6; `design/M7.md` Behavior rules ("port of `<name>`", "running drive loop at a port merge") and Contracts ("Script names in other scripts' output"); `plans/M7.md` row Y and Design question 12

## Context

`scripts/lock.sh` is the manager lease: one manager per project, held by an owner id, renewed by the drive loop and the footer hook, and serialized by a flock on `manager.mutex`. This ticket ports it to `scripts/lock.py` under the M7 port recipe (model first, `.py`, callers, delete the `.sh`). A defect here runs two managers on one project or blocks every caller, so the port keeps every `.sh` behavior, including its quirks, and takes the same mutex file with the same flock(2) call so a still-running `.sh` caller and `lock.py` exclude each other.

## Scope

Follow the design's port order inside this PR. Names are the design's: model file `tests/acceptance/models/lock.json`, test `tests/acceptance/test_lock_model.py` (a `ModelCase` subclass, ENG-264). (the new `lock.py`, `plugin.py`, `allow.py`, and the model files are added files, absent at the base)

**1. Model.** Add (new files) `tests/acceptance/models/lock.json` (`kind: stateful`, `origin.path: scripts/lock.sh`, `origin.commit` the PR base tip) and `test_lock_model.py`, passing on the live `lock.sh` before the `.py` exists. The header's every exit code is in `exits` and used (0, 2, 3, and the non-zero exit an unusable mutex path gives, recorded as the `.sh` returns it). States cover at least: no lock, a lock this owner holds, a live lock another owner holds (interactive and drive kinds), a lapsed lock, a design-lane lock beside a manager lock, a live yield request, and no yield request. Inputs cover each subcommand (`acquire` with and without `--force`, `--wait`, `--lane design`, `phase`, `release`, `status` with and without a project, `renew`, `end`, `yield-requested`) and the usage and environment error paths. Timing-dependent outcomes (lease lapse, `--wait` timeout) are split into inputs that set the lease or timeout env var, per the design; interleaving between concurrent calls is not modeled (the existing `test_lock.py` cases and item 5 below cover it). A model quirk of the `.sh` is recorded as is.

**2. `scripts/lock.py` (new).** `#!/usr/bin/env python3`, module docstring = the `lock.sh` header with each `lock.sh` changed to `lock.py`. Keep arguments, stdout and stderr lines, exit codes, environment variables, lock-file and yield-file names and JSON shape unchanged (the heredoc's logic becomes the module body; the shell around it becomes Python):
- The mutex: `<state>/manager.mutex`, opened for write and locked with `fcntl.flock(fd, LOCK_EX)` (flock(2), as the `flock` command does), held across the read-modify-write of the lock file. Not `fcntl.lockf`, not a pid file, not a different file: Linux does not make flock(2) and POSIX locks exclude each other, so any other primitive would let an old `lock.sh` caller and `lock.py` run at once. `yield-requested` and the `--wait` loop take no mutex, as today. (the new `lock.py`, `plugin.py`, `allow.py`, and the model files are added files, absent at the base)
- `acquire --wait` makes each attempt a separate run of this script's `acquire` (a subprocess through `plugin.script_cmd("lock", "acquire", ...)`, never an in-process call), so nothing is held between attempts and the attempt count seen from outside stays what the `.sh` produced. Its poll, deadline, 60-second notes, yield-file touch and removal on every exit path, and TERM/INT/HUP exit codes stay.
- `acquire` resolves the code repo through `plugin.script_cmd("code-repo", <project>)` as a subprocess.
- Hash, realpath, and time handling that the `.sh` did with `sha1sum`, `realpath`, `stat`, and `date` is done in Python with the same results for the same input. Where the commands failed (for example a project path whose parent does not exist), the exit code and message stay what the `.sh` gives, recorded in the model, not fixed.
- Messages that named `lock.sh` (usage lines, `lock.sh: no owner:`, `lock.sh: waiting up to`, `lock.sh: still waiting`, the lapsed-lease warning, the design-lane error, `positive_int`'s error) name `lock.py`. (the new `lock.py`, `plugin.py`, `allow.py`, and the model files are added files, absent at the base)

**3. Callers and text naming `lock.sh`.** Search `scripts/`, `bot/`, `hooks/`, `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, `templates/`, the README, and `tests/` (excluding frozen `migrations/*`) for `lock.sh` and `lock\.sh`. Sites found at the base, as a rule plus examples:
- Prompt call lines: a `bash "${CLAUDE_PLUGIN_ROOT}/scripts/lock.sh" ...` line becomes `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/lock.py" ...`, and prose naming `lock.sh` names `lock.py`. Examples: `commands/manage.md` (Manager lock, the acquire, phase, and release calls, Final summary, the auto-upgrade `lock.sh release` mentions), `commands/managers.md`, `commands/upgrade.md` (step 1 call and the `lock.sh status` output paragraph), `pipelines/milestone.md` (design-lane acquire), `references/manage/merge.md`. No `commands/upgrade.md` allow-rule check-list bullet names `lock.sh` at the base, so none is added or removed.
- Shell callers, each call line changed to `python3 "$<dir var>/lock.py"` (the file's own scripts-dir variable): `scripts/agent-phase.sh` (the `phase` call, plus its header comments), `scripts/upgrade-plan.sh` (the `status` call, its header, and its messages `upgrade-plan.sh: lock.sh status failed...` and `unreadable lock.sh status line`). `scripts/drive-loop.sh` already resolves every `lock` call per use after ENG-266; Scope here is only to remove whatever still names `lock.sh` there (the `lock_sh` literal path variable if it remains, header and comment text), without changing the call resolution or the literal-path check list, which holds `lock` only as a resolved name.
- Python and bot callers go through `script_cmd`/`plugin_cmd` (ENG-265) and need no call change. Their text naming `lock.sh` changes: `scripts/control.py` (docstring and `Failed("lock.sh status", ...)`), `scripts/design-ahead.py` (docstring, `lock.sh status failed`, `lock.sh status printed unreadable output`), `scripts/drive-end.py` (docstring and the `lock.sh status <project> ...` error messages), `scripts/run-pass.py` (docstring and the `<name> exit N` text for a `lock` call), `bot/run.py` and `bot/board.py` (docstrings, log lines `lock.sh status failed`, `lock.sh yield-requested failed`, comments), `hooks/register.ts` (header comments and any thrown text still naming `lock.sh`). Per the owner's decision (design, "Script names in other scripts' output"), each such message names `lock.py`, and every reader of such a line found by search accepts both forms; at the base the search found no code that parses these messages (they are error text read by people and asserted by tests), and the implementer re-runs the search and lists each reader it finds. (the new `lock.py`, `plugin.py`, `allow.py`, and the model files are added files, absent at the base)
- Tests: every test that runs, copies, stubs, or asserts text naming `lock.sh` switches to `lock.py` (a stub for the lock written as `lock.sh` into a copied plugin dir becomes a `lock.py` stub; a copy list names `lock.py` and, where its caller needs the resolver, `plugin.py`). Examples found: `test_lock.py` (the runner path, the `Waiter` and spy helpers, the text constants `WAITING`/`WAIT_USAGE`, usage assertions), `test_agent_phase.py`, `test_control.py`, `test_design_ahead.py`, `test_drive_end.py` (the `plugin_copy` stub and the message assertions), `test_drive_end_sweep.py`, `test_drive_loop.py` (`WATCH_LOCK_SH` and lock runs), `test_run_pass.py`, `test_take_request.py`, `test_upgrade_plan.py` (`COPIED`, the stub, the message assertion), `bot/tests/test_discord.py` (`LOCK_SH`, docstrings). Left as they are because they are data about old rules, not calls: `test_task_clones_migration.py` (rule at an old path) and `test_allow_coverage.py` helper cases that use `lock.sh` as a sample string, and `migrations/*`. The `allow` table already emits both forms (ENG-267), so `allow.py` is not edited. (the new `lock.py`, `plugin.py`, `allow.py`, and the model files are added files, absent at the base)
- When the `lock.py` read-write path of the pass driver or the drive loop times out waiting for the mutex (`bot/run.py` `LOCK_READ_TIMEOUT`, `drive-end.py` `LOCK_TIMEOUT`), the values stay. (the new `lock.py`, `plugin.py`, `allow.py`, and the model files are added files, absent at the base)

**4. Delete `scripts/lock.sh`.** The model's `origin.commit` is the PR base tip, which the reviewer checks.

**5. Mixed-implementation exclusion.** `test_lock.py` (or the model test) adds cases that hold the mutex from outside `lock.py` and assert `lock.py` waits: (a) through the archived `lock.sh` (`Scratch.old_scripts(<commit>)`) while it is inside its critical section, and (b) through a direct flock(2) on the same file; each asserts `lock.py` does not complete until the holder lets go and then completes normally. How the test stalls the archived script (for example a `python3` shim first on its PATH) is the implementer's choice.

**6. Docs and comments made untrue.** Searched `docs/`, the README, CLAUDE.md, `templates/`, the prompt directories, the code repo's source comments, and `bot/` for `lock.sh`: no `docs/`, README, CLAUDE.md, or `templates/` site names it at the base. The sites are those in item 3. Also, `drive-loop.sh`'s header paragraphs on the yield request and manager lock name `lock.sh`.

**Out of scope:** `migrations/*.sh` and `.md` (frozen); the `allow` table; the `agent-phase`, `upgrade-plan`, and `drive-loop` ports themselves (their later ports replace the files); changing any lock behavior, including the `--wait` and yield quirks; the hook's resolver (ENG-265); modeling concurrent interleaving.

## Diagrams

```mermaid
flowchart LR
  subgraph callers
    P["prompts (manager, upgrade, managers)"]
    D["drive-loop.sh renewer and calls"]
    H["footer hook"]
    B["bot/run.py"]
    PY["control.py, drive-end.py, run-pass.py, design-ahead.py"]
    SH["agent-phase.sh, upgrade-plan.sh"]
  end
  P -->|"python3 lock.py ..."| L["scripts/lock.py"]
  D -->|"script_cmd per call"| L
  H -->|"scriptCmd per call"| L
  B -->|"plugin_cmd per launch"| L
  PY -->|"script_cmd"| L
  SH -->|"python3 $dir/lock.py"| L
  L -->|"flock(2) manager.mutex"| M[("manager.mutex")]
  OLD["a running old lock.sh"] -->|"flock(1) same file"| M
  L -->|"atomic replace"| F[("manager-hash.json, drive-hash.yield")]
```

## Acceptance criteria

- [ ] `tests/acceptance/models/lock.json` loads without `ModelError`, covers every subcommand and the exit codes the header documents, and `test_lock_model.py` passes on both impls (the archived `lock.sh` at `origin.commit` and the live `lock.py`) for every transition. A mutation of `lock.py` that changes a documented exit code, a printed `HELD`/`ACQUIRED` line, or the state a transition leaves (for example `release` not removing a lapsed lock) fails a model test.
- [ ] Exits, stdout, and stderr of every subcommand match the `.sh`, with `lock.sh` in messages replaced by `lock.py`: the existing `test_lock.py` cases (acquire, force, re-acquire updating the mode, `phase`, `release` under a drive pass, `status`, `renew`, `end`, lanes, usage and no-owner errors, lapsed-lease warning, `yield-requested` lease handling) pass against `lock.py` with their assertions kept apart from the name change.
- [ ] `acquire --wait` still makes one separate run of `acquire` per attempt and holds nothing between them: the count of attempts observed from outside is what the `.sh` gave for a free lock, a lock held to the timeout, a timeout of 0, a holder released mid-wait, and a lease lapsing mid-wait; the yield request is kept fresh while waiting and removed on timeout, success, and on TERM, INT, and HUP with the exit codes the `.sh` gave. An implementation that retries inside one process fails the attempt-count cases.
- [ ] Mutex: a test fails if `lock.py` uses a lock that does not exclude flock(2) holders. With the mutex held through the archived `lock.sh` inside its critical section, a `lock.py acquire` does not finish until the holder exits, then finishes with `ACQUIRED`; the same with a direct flock(2) holder (Scope item 5). A mutation to `fcntl.lockf` or to a differently named mutex file makes these fail. Calls that take no mutex (`yield-requested`, the `--wait` loop's own waiting) are not blocked by it, as the existing "other calls run while waiting" case shows.
- [ ] State-file compatibility: a lock written by the archived `lock.sh` is read, renewed, phased, released, and reported by `lock.py` (and the reverse), and the manager lock file name, the lane file name, and the yield file name `lock.py` computes for a project equal the archived script's for the same project path, including a symlinked project path. A name computed from the unresolved path fails the symlink case.
- [ ] An unusable mutex path (the existing test makes `manager.mutex` a directory) ends `acquire` with the same non-zero code the `.sh` returns, not 3, and `--wait` stops at once with that code after one attempt.
- [ ] `lock.py` resolves the code repo through `code-repo` as a subprocess: with `code-repo` only as `.py`, a stub `code-repo.py` that records its argv is called with the project on `acquire`, and its output lands in the lock's `repo` field; a failing `code-repo` fails `acquire` as the `.sh` did (the exit and message are pinned by the model).
- [ ] `test_allow_coverage.py` passes, which checks every prompt call line against an allow rule (the `lock.py` rule exists after ENG-267), and `test_load_budget.py` passes. No prompt, doc, or comment outside `migrations/` names `lock.sh` as a script to call or as the source of a line (review reads the sites in Scope item 3; the doc and prompt wording is not runnable).
- [ ] `agent-phase.sh` and `upgrade-plan.sh` call `lock.py` and their existing tests pass with the name changes only: a phase recorded through the hook shows in `lock.py status`, and a failing `lock` in `upgrade-plan.sh` still exits 2 with a message naming `lock.py`.
- [ ] A message another script prints about a failed lock call names `lock.py` (control, drive-end, design-ahead, run-pass, upgrade-plan, bot log lines), each case asserted by the test of the script that prints it, and a reader that parses such a line (if the implementer's search finds one) accepts both the `.sh` and `.py` spelling, tested on an old-spelling line.
- [ ] `drive-loop.sh` still runs a full loop (lock acquire, renewer, phase, yield check, release) against `lock.py` with no `lock.sh` in the plugin root, and `test_drive_loop.py` keeps its assertions apart from path and name changes.
- [ ] With only `lock.py` present in the plugin root (no `lock.sh`), the drive loop, the bot's lock reads, the footer path, `agent-phase`, and `upgrade-plan` tests all pass: a leftover call of the deleted file fails them.
- [ ] `python3 -m py_compile scripts/lock.py` passes, and `lock.py`'s docstring is the old header with `lock.sh` changed to `lock.py` (review reads it). The full acceptance suite (`scripts/test-parallel.sh`), the model tests, `test_allow_coverage.py`, and `test_load_budget.py` pass; `bot/tests` run where `discord.py` is installed (CI).
- [ ] The implementer's report lists every test it edits and every reader of a `lock.sh`-naming line the search found.
- [ ] No INVARIANTS.md regressions

## Open questions

none
