# ENG-178 review 8

- Ticket: ENG-178, "Resume the drive after an interactive manager releases the lock" (Bug, risk high)
- Branch: `eng-178-drive-resume-after-interactive` at 8183806f5d55c9dff3fd85db23ab020ccad472c8, base `origin/main` (a15e37b)
- Mode: full review (first review of this implementation). Scratch: `review-eng-178-drive-resume-after-interactive`.

## Blocking findings

- `scripts/drive-loop.sh:673-674` (with `bot/run.py:213`) - contract (spec gap) - a `--lean` loop that yields now resumes as a full, non-lean drive. The yield stop leaves a request in the `at=`/`source=` format, and the bot always starts that request as `drive-loop.sh --from-answer`, with no `--lean`. A lean loop is hand-started to keep costs down: low-risk tickets only, sonnet or haiku only, no designer, planner, or retro (guide.md:485-491). When an interactive `/code-factory:manage` takes it over, the bot now starts a full drive after the release. That drive picks up standard and high work and runs the strongest models. This happens on any served project, including one with `driveOnAnswer: false`, since a request is taken whatever `driveOnAnswer` says (`test_a_request_is_removed_then_started_once`). At the base, the loop just ended. The repo's other restart keeps the mode: the clean-exit rerun is `exec bash ... ${lean:+--lean}` (drive-loop.sh:677). The ticket fixes the request format (`control.py write_request`, "a source naming the loop") and never mentions `--lean`, so the implementer cannot carry the mode without a contract change. It also makes two new sentences overclaim for a lean loop: guide.md:298-299, "The stopped drive leaves a drive request, from which the question bot starts it again", and the drive-loop.sh header, "from which the question bot starts the loop again". Direction: the spec decides, under Spec gaps.

## Acceptance criteria

1. pass. `test_a_held_manager_lock_under_from_answer` (ta:563) has two rows.
   - Interactive row: exit 0, no claude call. The request sits at the `intake.drive_request_path` path. The flock was free and the manager lock held when it appeared. The output carries the "deferred" line with the holder summary and no "routes the answer".
   - `drive` holder row: no request, and today's line.
   - The implementer recorded a base failure at ta:580, with no request left.
2. pass. `test_a_yield_stop_leaves_a_request_after_releasing_its_locks` (ta:597) has rows for a yield before pass 1 and a yield before pass 2.
   - Each records `flock=free manager=free` at the moment of the `mv`, through the PATH shim. That is deterministic, not polled.
   - The write-before-release and write-before-`exec 9>&-` mutations fail at ta:613.
   - At the base, the run fails at ta:612.
3. pass. `test_a_start_during_a_yielding_pass_loses_no_request` (ta:615): a nested `--from-answer` start queues on the held flock, then a lock-blind sweep spends the first request. The request is still present afterwards. The moved-write mutation fails at ta:626, and the base fails at ta:625.
4. pass. Row "normal end without a yield" (ta:604): no request, no watched write. The `if true` mutation fails at ta:612.
5. pass. `test_a_request_waits_while_an_interactive_manager_holds_or_waits_for_the_lock` (td:793) has five rows: release, lapse, yield with the lock free, yield with a drive-loop holder, and a drive-loop holder with no yield. The mutations for check-after-remove, any-holder-blocks, and yield-ignored each fail a row.
6. pass. `test_a_failed_lock_read_does_not_hold_the_request_back` (td:821) has four rows:
   - status exit 1;
   - output that is not JSON;
   - JSON that is not a record;
   - `yield-requested` exit 2.

   Each row takes and starts once, and logs a WARNING.
7. pass. `test_the_drive_resumes_once_the_interactive_holder_releases` (td:843) uses the real `lock.sh` interactive holder and the real `take_request`. Its stub start re-leaves the request. There is no start while the holder is live, and one start after the release. The docstrings of both halves say the halves join at the request path.
8. pass. `test_a_second_deferral_replaces_the_request` (ta:588): two writes, one file, no temp file left behind. `leave_request` writes `mktemp` in the state dir, then `mv -f`.
9. pass as written. The Answering-questions and Manager-locks sections of guide.md state the resume, and no sentence says the answer is dropped or waits for the next start. For a `--lean` loop, "starts it again" overclaims; see the blocking finding.
10. unverified in part.
    - INVARIANTS: no regression (below).
    - `commands.lint` passes in the scratch (shellcheck present).
    - `commands.unit`: 116 run, OK, with 39 skipped locally because discord.py is absent. The implementer recorded 116 passing with discord.py installed.
    - I ran no acceptance suite (acceptance-test owns it). The implementer's record shows all 58 tests in `test_drive_loop.py` passing, including the pre-existing case where a held flock makes `--from-answer` touch `.rerun`.

## Invariants touched

- No owner answer is lost (`bot/**`): holds.
  - The QUESTIONS.md write paths are untouched.
  - `take_request` now keeps the request in place instead of spending it at a held lock.
  - A failed read falls back to today's take-and-start, and is logged.
- Rules agree across agents: holds. No file in `agents/`, `commands/`, `pipelines/`, or `references/` states the dropped-answer behavior.
  - `commands/manage.md:1257` still holds.
  - `commands/file.md:49` and `commands/drive.md:44`, "the drive request waits for the owner's bot", also still hold.
- Merging stays gated (`scripts/**`): holds. No gh PR call was added.
- Plugin paths stay portable: no `commands/`, `agents/`, or `pipelines/` edit.
- State upgrades are never skipped: not touched. There is no template, migration, or `*state*.sh` change, and the request format is unchanged.

## Contract checks

- Ordering: the held-interactive exit runs `exec 9>&-` before `leave_request` (dl:165-166). The yield stops kill the renewer, `release`, run `trap - EXIT`, and run `exec 9>&-` before `leave_request` (dl:669-674). This matches the Scope ordering rule.
- Yield handoff: the waiter's yield file is removed only by the waiter's EXIT trap, after its acquire succeeded (lock.sh:124-131). So between the loop's release and the interactive acquire, either the yield request or the interactive holder is always live, and `take_request` never spends the request in that gap.
- `yielded` implies `status == 0`: every in-loop `status=1` is followed by `break`, and the discovery `status=1` excludes the pre-pass-1 yield (if/else at dl:516-523). So the widened end-block condition changes no exit code.
- Pre-existing tests edited: none. The shared `STUB` gained a `start_from_answer` step. That is setup, not an assertion.
- Mutation record: `mutation-items.sh` printed 45 items. Every item has a row in the implementer-7 Mutation checks table, failing at the item's own `file:line`. Two rows fail inside the helper the item names: td:773 through its call at :816, and ta:561 at its own line.
- Bug regression: recorded at base a15e37b. It fails on the named assertions: no request (ta:582/612/625), the stale line (ta:580), and a drive started while held (td:814/859).
- Spec-checklist: names match CONTEXT.md, nothing is out of scope, no invented constant. `LOCK_READ_TIMEOUT = 30` bounds a subprocess wait and answers no open question.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- `scripts/drive-loop.sh:166`: `leave_request` returning 1, from a failed `mktemp` or `mv`, exits 1 under `set -e` before the "deferred" line prints. The bot logs nothing beyond the exit, and the request is lost silently. The yield stop behaves the same at dl:674. A one-line stderr message on failure would leave evidence in `drive-loop.log`.
- `bot/run.py:173-174` parses the same `lock.sh status` output as `control.py:lock_holder`. That is acceptable, since one is async and the other sync.

## Coverage

- Files reviewed: `scripts/drive-loop.sh`, `bot/run.py`, `bot/tests/test_discord.py`, `tests/acceptance/test_drive_loop.py`, `docs/guide.md`. Read for reference: `scripts/lock.sh`, `scripts/control.py`, `bot/intake.py`.
- Sibling comparison:
  - The `sys.path` import of `intake` matches `tests/acceptance/test_control.py:15-19`.
  - `leave_request` matches `control.py:write_request` (temp file in the state dir, then replace).
  - The `RequestLoopTest` helpers follow the existing `board`/`request`/`run_loop` style.
- REPO.md Review checklist:
  - Every diff: no REPO.md field change, and no plugin paths in commands.
  - Scripts: the git commands are unaffected, nothing new runs under systemd, and there is no new destructive step.
  - Bot: no interaction handler changed. The new subprocess is bounded by `LOCK_READ_TIMEOUT` and killed on timeout.
  - Engine prompts and Hook: not touched.
- UI inspection: not run (`commands.preview` is empty, and there is no browser UI).
- I did not run the acceptance suite or the discord-dependent unit tests: discord.py is not installed in the sandbox.

## Spec gaps

- Scope (`scripts/drive-loop.sh` yield stops and `bot/run.py` `take_request`): the spec must decide what a `--lean` loop's yield stop resumes. Today it leaves a request the bot starts as a full non-lean `--from-answer` drive, a costlier mode than the one the owner chose. The implementer cannot change this, because the ticket fixes the request format to `control.py write_request`'s and names no lean field. Proposed fix: carry the mode the way the clean-exit rerun does (`${lean:+--lean}`). For example, the loop writes a `lean=yes` field (or an equivalent source), and `take_request` passes `--lean` for it, with a criterion that a lean loop's yield resumes as `--lean`. Alternatively, a lean loop's yield leaves no request and the guide says so. The ticket agent decides; it needs no owner input unless it changes the request format beyond a field the bot only reads.

## Verdict
verdict: NEEDS_SPEC
tip: 8183806f5d55c9dff3fd85db23ab020ccad472c8
