# ENG-178: Resume the drive after an interactive manager releases the lock

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: high
  <!-- strongModelTriggers: changes behavior the "No owner answer is lost" invariant guards, and the
       order of lock, request, and start across the bot and drive-loop.sh. No criticalPaths entry. -->
- **Invariants**: No owner answer is lost (`bot/**`: the answer reaches QUESTIONS.md but the work it unblocks is dropped); Rules agree across agents (`docs/guide.md` statements are edited, no `agents/`, `commands/`, `pipelines/`, or `references/` prompt states the dropped-answer behavior); Merging stays gated (`scripts/**`: the change starts no PR step); Plugin paths stay portable (`commands/**` is edited only if a sentence there needs it, with `${CLAUDE_PLUGIN_ROOT}` paths)
- **Unverified assumptions**: none
- **LOC estimate**: 85 (`scripts/drive-loop.sh` request write after the lock release at the held-lock exit and at both yield stops about 35; `bot/run.py` `take_request` lock and yield checks about 40; doc comments and guide text excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #237; BACKLOG.md item "GitHub issue #237: the drive is not resumed after an interactive manager releases the lock"; discovery/standalone-2026-11-28-1.md item 1

## Context

An owner answer that reaches `drive-loop.sh --from-answer` while an interactive manager holds the project lock is dropped: the script prints "it routes the answer before it ends" and exits 0, leaving no marker, and a non-drive interactive mode (retro, milestone) ends without running the gates, so the unblocked work sits idle until a later answer or a bot restart. The same gap exists when a loop ends at `yield-requested` ("stopped before pass N: an interactive session is waiting for the manager lock"): nothing restarts the drive after that session releases. The fix must keep the answer's drive pending until the lock is free, without a second manager ever starting beside the interactive one, and without a window in which a bot sweep can spend the pending request on a start that exits at a lock.

### Cause

`scripts/drive-loop.sh`, the manager-lock acquire block (`if ! held=$(bash "$lock_sh" acquire "$project" drive-loop)`): under `--from-answer` it exits 0 and writes nothing, while the `.rerun` marker only helps a loop that already runs. The two yield stops (before pass 1, and at the top of the pass loop; `yielded=1`) skip the clean-exit rerun check by design and also write nothing. `bot/run.py` `take_request` removes a drive request before starting the drive, so even a request written by `control.py` is spent by a start that then exits at the held lock (design M2, "Interactive manager takes the lock between the request and the bot's start"). Nothing in the bot, `lock.sh release`, or the loop re-checks for deferred work after an interactive release.

A request written while the writing loop still holds its own locks is spent the same way: a sweep in that window sees a `drive` holder (not interactive), removes the request, and starts `drive-loop.sh --from-answer`, which finds the loop's flock held, touches `.rerun`, and exits 0; the yielded loop skips the rerun check, so the drive never resumes. The same holds at the held-interactive exit, which still holds the loop's flock (fd 9) when it would write.

### Evidence

Issue #237 quotes `~/.local/state/code-factory/drive-loop.log`: a loop stopped before pass 2 for a waiting interactive session, a later `--from-answer` start printed "a manager is already running ... interactive manager (...), mode retro", the retro session released at about 12:00, and no drive started although `next.sh` picked `run` with `forced: yes`. `tests/acceptance/test_drive_loop.py` covers the flock-held `--from-answer` start (`.rerun` touched) and the yield stops (nothing run), but no test starts `--from-answer` with the manager lock held by an interactive holder, and none asserts what remains after a yield stop, so neither gap was caught. `bot/tests/test_discord.py` `RequestLoopTest` never holds a manager lock.

### Ruled out

`lock.sh` is correct as it stands: `acquire` returns `HELD interactive ...` (exit 3) and `status` prints the holder's `kind`; the lease lapses when the interactive session dies, so a request waiting on a dead session does not wait forever, and a yield request (`drive-<hash>.yield`) stops counting within a lease when its waiter dies. `control.py drive` already refuses while an interactive manager holds the project (exit 3), so only the bot-start paths (`answered_in`, a request from `file`, boot drives) and the yield stops lose work.

Docs: `docs/guide.md` Answering questions from Discord (drive requests and `/drive`), `docs/guide.md` Manager locks and the footer label (the yield sentence)

## Scope

- `scripts/drive-loop.sh`: leave a deferred drive request, the file `control.py` `write_request` writes (`bot/intake.py` `drive_request_path`: `drive-<key>.request` in the state dir, key the first 16 hex digits of the sha1 of the project's real path, which the script already computes as `key`), written atomically with a source naming the loop, at three exits:
  - when the manager-lock acquire is refused under `--from-answer` and the holder is interactive (the `HELD interactive ...` line), before the exit 0. A holder that is not interactive keeps today's exit.
  - at both yield stops (the one before pass 1 and the one at the top of the pass loop).
  - Ordering rule for all three: the request is written only after the loop has released every lock it holds at that exit, its flock (fd 9) and, at a yield stop, the manager lock (stop the renewer, `lock.sh release`, clear the EXIT trap, as the clean-exit block already does). So a `--from-answer` start that finds the flock held can only happen before the write, and every start after the write takes the flock and reaches the manager-lock check itself.
  - Update the header comment's statements of these exits (the yield paragraph's "the loop does not restart for a queued answer, which stays queued for the next start" and the `--from-answer` held-lock exit).
- `bot/run.py` `take_request`: before it removes a project's request, read the project's manager lock with `lock.sh status <project>` (the call `control.py` `lock_holder` makes) and its yield request with `lock.sh yield-requested <project>` (exit 0 live, 3 none). Leave the request file in place and start nothing while either a live interactive manager holds the project or a live yield request exists (an interactive session is waiting for the lock, so a start now would take the lock ahead of it or exit at it); take it on a later sweep once neither holds. A drive-loop holder alone does not block. A failed or unparsable status read, or a `yield-requested` exit other than 0 or 3, does not block: the request is taken and started as today and the failure is logged, which is safe because `drive-loop.sh` re-leaves the request when it finds an interactive holder or yields. The `covered` (boot drive) rule is unchanged. Update the module docstring's request sentence and the `request_loop` docstring ("A request is removed before its drive starts").
- Search for other starts of `drive-loop.sh` that would drop an answer the same way: `bot/run.py` `answered_in` and `start_boot_drives` both start with `--from-answer`, so they are covered by the `drive-loop.sh` change; no other caller exists (`grep` of `bot/`, `scripts/`, `commands/` found only these and `control.py`'s request).
- Docs made untrue: `docs/guide.md` states that a drive request is taken by the bot within seconds and that `/drive` is refused while an interactive manager holds the project (Answering questions from Discord), and that the loop ends before its next pass when an interactive session waits, "without restarting for an answer queued meanwhile; that answer waits for the next start" (the `driveOnAnswer` paragraph); each gains the rule that the drive is deferred and resumes after the interactive manager releases. `scripts/control.py` module docstring ("A request is a file ... left for the question bot") and `commands/drive.md` / `commands/file.md` only if a sentence there says an answer or request is spent when an interactive manager holds the project (the search found none; edit none otherwise). `commands/manage.md`'s "A loop ends before its next pass when an interactive session is waiting for the lock" stays true and is not edited.
- Tests (rule): add acceptance cases in `tests/acceptance/test_drive_loop.py` for the loop side and cases in `bot/tests/test_discord.py` (`RequestLoopTest`) for the sweep. Any existing test that pins the old behavior (a held-interactive `--from-answer` exit that leaves no file, a yield stop that leaves no file, a request removed whatever the lock) gets the new expected value; any other test keeps its assertions, with the lock and yield reads `take_request` now makes pointed at a temp state dir holding no lock and no yield request so the existing `RequestLoopTest` cases stay hermetic (example: `test_a_request_is_removed_then_started_once`).

**Out of scope:** `lock.sh` (no release hook, no change to acquire, status, or yield); starting a drive from `lock.sh release`; changing `control.py drive`'s refusal; the state-dir design doc `design/M2.md` row for the interactive-takes-lock race (designer-owned); retrying a drive whose loop failed for another reason.

## Diagrams

```mermaid
sequenceDiagram
    participant Bot as bot/run.py request_loop
    participant DL as drive-loop.sh
    participant Lock as lock.sh (manager lock, yield request)
    participant Req as drive-key.request (state dir)
    Note over Bot,Req: read phase
    Bot->>Lock: status project, yield-requested project
    Lock-->>Bot: interactive holder or none, yield live or none
    Note over Bot,Req: act phase
    alt interactive holder live, or yield request live
        Bot->>Req: leave it in place, start nothing
    else lock free or a drive loop, no yield request
        Bot->>Req: remove
        Bot->>DL: start --from-answer
        DL->>DL: flock (held: touch .rerun, exit 0)
        DL->>Lock: acquire
        alt refused, interactive holder (race, or answer path)
            DL->>DL: release flock
            DL->>Req: write request
        else acquired
            DL->>DL: debounce, passes
        end
    end
    Note over DL,Req: record phase: a yield stop releases the manager lock and the flock, then writes the request
    Bot->>Req: a later 5 s sweep finds it; once no interactive holder and no yield request, it is taken and started
```

## Acceptance criteria

- [ ] A regression test starts `drive-loop.sh --from-answer` with the manager lock held by a live interactive holder: it exits 0, starts no claude session or pass, and leaves a drive request in the state dir keyed as `drive_request_path` keys it (the test asserts the path `bot/intake.py` returns, so a different key fails). At the base no request exists. A holder of kind `drive` is a second case that leaves no request.
- [ ] (respec 1) A regression test ends a loop at each yield stop (a live yield request before pass 1, and one that appears before a later pass): the loop exits 0 with a drive request present afterwards, where the base leaves none, and at the moment the request first exists the loop's flock and the manager lock are both free. The test observes that moment deterministically (not by polling for a short window), so it fails when the request is written before either lock is released.
- [ ] (respec 1) The yield window loses no request: a `--from-answer` start that finds a yielding loop's flock held (it touches `.rerun` and exits 0), followed by the loop's yield stop, leaves a drive request present after the loop exits. A test fails if the yield stop writes the request before releasing its locks and a sweep in between spends it, or if the loop writes nothing at the yield stop.
- [ ] A loop that ends normally with no yield and no interactive holder leaves no drive request (a test fails if the request is written unconditionally).
- [ ] (respec 1) `request_loop` leaves a project's request file in place and calls `start_drive` zero times while a live interactive manager holds the project, and also while a live yield request exists with the lock held by a drive loop or free; a later sweep, once the lock is released (or lapses) and no yield request is live, removes it and starts exactly one drive. A mutation that checks the lock after removing the request, that treats any holder (not only interactive) as blocking, or that ignores the yield request fails a test: a drive-loop holder case with no yield request starts the drive as today.
- [ ] (respec 1) A `lock.sh status` failure or unparsable output, or a `yield-requested` exit other than 0 or 3, does not block the request: it is taken and started once, and the failure is logged.
- [ ] (respec 1) The chain across the bot and the loop is verified in two halves joined at the request path, and the tests say so: the loop half is the first criterion's acceptance case (the real loop's held-interactive exit leaves the file at the path `drive_request_path` returns); the bot half is a `RequestLoopTest` case with a real `lock.sh` interactive holder in a temp state dir, the real `take_request`, and a stub `start_drive` that leaves the request at that path again (standing in for the loop's held-interactive exit): a sweep with the lock free takes the request, the interactive lock is then taken, the stub re-leaves the request, sweeps while the holder is live start nothing, and after `lock.sh release` one sweep starts exactly one drive. A test fails if a sweep starts a drive while the holder is live or none starts after the release.
- [ ] A request left by the loop for the same project twice leaves one request file, not two (atomic replace, same path).
- [ ] The `docs/guide.md` sections named in Scope state that the drive resumes after the interactive manager releases, and no statement there says an answer or request is dropped, or waits for the next start, while an interactive manager holds or waits for the project.
- [ ] No INVARIANTS.md regressions; the pre-existing flock-held `--from-answer` case (touches `.rerun`, exit 0) and the unit and acceptance suites pass.

## Open questions

none

## Re-spec 1 - 2026-11-28

- Underspecified: the yield stops wrote the request while the loop still held its locks, so a sweep in that window (seeing a `drive` holder) could spend it on a start that exits at the flock; the bot-to-loop chain had no stated test.
- Changed: the loop writes the request only after releasing its flock and manager lock at all three exits; `take_request` also defers while a live yield request exists; new criteria for the release ordering and the yield window; status-failure criterion covers `yield-requested`; the chain is stated as two halves joined at the request path, with the `RequestLoopTest` case named; existing `RequestLoopTest` cases stay hermetic.
- Branch work: none exists for this ticket.
