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
- **LOC estimate**: 105 (`scripts/drive-loop.sh` request write after the lock release at the held-lock exit and at both yield stops, with the lean field, its no-clobber create, and the failure line, about 50; `bot/run.py` `take_request` lock and yield checks and the lean read about 45; doc comments and guide text excluded)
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

- `scripts/drive-loop.sh`: leave a deferred drive request, the file `control.py` `write_request` writes (`bot/intake.py` `drive_request_path`: `drive-<key>.request` in the state dir, key the first 16 hex digits of the sha1 of the project's real path, which the script already computes as `key`), at three exits. (respec 3) Its content is the `key=value` lines `control.py` writes (`at=` and a `source=` naming the loop), plus a `lean=yes` line when the loop runs with `--lean`, so the resumed drive keeps the mode the loop ran in, as the clean-exit rerun already does (`${lean:+--lean}`). `control.py` `write_request` is unchanged: its requests carry no `lean` field and start a full drive, as today. Precedence, since requests share one path: a request without `lean=yes` is a full drive and supersedes a lean one. A loop without `--lean` replaces any request atomically (temp file in the state dir, then rename), as today. A `--lean` loop creates its request with one atomic no-clobber operation (for example a hard link of the temp file onto the path), so a request already present, or one `control.py` or another loop lands at any moment before the create, is left as is and is never downgraded to lean; finding the path taken counts as success. The exits:
  - when the manager-lock acquire is refused under `--from-answer` and the holder is interactive (the `HELD interactive ...` line), before the exit 0. A holder that is not interactive keeps today's exit.
  - (respec 2) The interactive-holder branch's stdout line replaces today's "a manager is already running for <slug>; it routes the answer before it ends: ..." (false for an interactive holder once the drive is deferred, since a retro or milestone mode never routes the answer; it is the evidence in `drive-loop.log`): it states the drive is deferred until the lock is released and still names the holder summary. A non-interactive holder keeps today's line.
  - at both yield stops (the one before pass 1 and the one at the top of the pass loop).
  - Ordering rule for all three: the request is written only after the loop has released every lock it holds at that exit, its flock (fd 9) and, at a yield stop, the manager lock (stop the renewer, `lock.sh release`, clear the EXIT trap, as the clean-exit block already does). So a `--from-answer` start that finds the flock held can only happen before the write, and every start after the write takes the flock and reaches the manager-lock check itself.
  - (respec 3) A request write that fails (any failure other than a lean create finding the path taken) is not silent: the loop prints a line on stderr naming the request path and saying the drive will not resume from it, and exits non-zero, at all three exits. The bot sends a loop's stderr to `drive-loop.log`, so the line is the evidence there.
  - Update the header comment's statements of these exits (the yield paragraph's "the loop does not restart for a queued answer, which stays queued for the next start" and the `--from-answer` held-lock exit). (respec 3) Its Drive request paragraph ("here with source=drive-loop ... from which the question bot starts the loop again") states the `lean=yes` field and the precedence rule, so "starts the loop again" holds for a `--lean` loop.
- `bot/run.py` `take_request`: before it removes a project's request, read the project's manager lock with `lock.sh status <project>` (the call `control.py` `lock_holder` makes) and its yield request with `lock.sh yield-requested <project>` (exit 0 live, 3 none). Leave the request file in place and start nothing while either a live interactive manager holds the project or a live yield request exists (an interactive session is waiting for the lock, so a start now would take the lock ahead of it or exit at it); take it on a later sweep once neither holds. A drive-loop holder alone does not block. A failed or unparsable status read, or a `yield-requested` exit other than 0 or 3, does not block: the request is taken and started as today and the failure is logged, which is safe because `drive-loop.sh` re-leaves the request when it finds an interactive holder or yields. The `covered` (boot drive) rule is unchanged. (respec 3) When it takes a request whose content has a `lean=yes` line, it starts the drive with `--lean` as well as `--from-answer`; a request without that line, or with content that does not parse, starts with `--from-answer` alone, as today. Update the module docstring's request sentence, the `request_loop` docstring ("A request is removed before its drive starts"), and the `request_source` docstring ("the request's content is only logged", untrue once `lean` is acted on).
- Search for other starts of `drive-loop.sh` that would drop an answer the same way: `bot/run.py` `answered_in` and `start_boot_drives` both start with `--from-answer`, so they are covered by the `drive-loop.sh` change; no other caller exists (`grep` of `bot/`, `scripts/`, `commands/` found only these and `control.py`'s request).
- Docs made untrue: `docs/guide.md` states that a drive request is taken by the bot within seconds and that `/drive` is refused while an interactive manager holds the project (Answering questions from Discord), and that the loop ends before its next pass when an interactive session waits, "without restarting for an answer queued meanwhile; that answer waits for the next start" (the `driveOnAnswer` paragraph); each gains the rule that the drive is deferred and resumes after the interactive manager releases. (respec 3) The Manager locks sentence "The stopped drive leaves a drive request, from which the question bot starts it again" and the `driveOnAnswer` paragraph's "the drive ... resumes once that session releases the lock" must hold for a `--lean` loop: they, or the `--lean` paragraph (For a cheap unattended drive), state that a lean drive resumes lean, and that a full request (an answer or `/drive`) waiting at the same time wins. `scripts/control.py` module docstring ("A request is a file ... left for the question bot") and `commands/drive.md` / `commands/file.md` only if a sentence there says an answer or request is spent when an interactive manager holds the project (the search found none; edit none otherwise). `commands/manage.md`'s "A loop ends before its next pass when an interactive session is waiting for the lock" stays true and is not edited.
- Tests (rule): add acceptance cases in `tests/acceptance/test_drive_loop.py` for the loop side and cases in `bot/tests/test_discord.py` (`RequestLoopTest`) for the sweep. Any existing test that pins the old behavior (a held-interactive `--from-answer` exit that leaves no file, a yield stop that leaves no file, a request removed whatever the lock) gets the new expected value; any other test keeps its assertions, with the lock and yield reads `take_request` now makes pointed at a temp state dir holding no lock and no yield request so the existing `RequestLoopTest` cases stay hermetic (example: `test_a_request_is_removed_then_started_once`). (respec 3) A loop without `--lean` still writes exactly the `at=`/`source=drive-loop` content, so a test pinning that content keeps it; `tests/acceptance/test_control.py` pins `control.py`'s content, which this ticket does not change. A test that observes the request write through a shim of the command the write uses (example: the `mv` shim in `test_drive_loop.py`) also observes the lean create.

**Out of scope:** `lock.sh` (no release hook, no change to acquire, status, or yield); starting a drive from `lock.sh release`; changing `control.py drive`'s refusal; the state-dir design doc `design/M2.md` row for the interactive-takes-lock race and its Drive request file statement that the bot uses the content only in its log line (designer-owned; the design already names `lean=yes` as an additive key); retrying a drive whose loop failed for another reason.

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
        Bot->>DL: start --from-answer (plus --lean when the request has lean=yes)
        DL->>DL: flock (held: touch .rerun, exit 0)
        DL->>Lock: acquire
        alt refused, interactive holder (race, or answer path)
            DL->>DL: release flock
            DL->>Req: write request (lean loop: lean=yes, no-clobber)
        else acquired
            DL->>DL: debounce, passes
        end
    end
    Note over DL,Req: record phase: a yield stop releases the manager lock and the flock, then writes the request
    Bot->>Req: a later 5 s sweep finds it; once no interactive holder and no yield request, it is taken and started
```

## Acceptance criteria

- [ ] A regression test starts `drive-loop.sh --from-answer` with the manager lock held by a live interactive holder: it exits 0, starts no claude session or pass, and leaves a drive request in the state dir keyed as `drive_request_path` keys it (the test asserts the path `bot/intake.py` returns, so a different key fails). At the base no request exists. A holder of kind `drive` is a second case that leaves no request. (respec 2) The interactive-holder case's output says the drive is deferred and names the holder summary, and does not say the manager routes the answer; the `drive` holder case keeps today's line.
- [ ] (respec 1) A regression test ends a loop at each yield stop (a live yield request before pass 1, and one that appears before a later pass): the loop exits 0 with a drive request present afterwards, where the base leaves none, and at the moment the request first exists the loop's flock and the manager lock are both free. The test observes that moment deterministically (not by polling for a short window), so it fails when the request is written before either lock is released.
- [ ] (respec 1) The yield window loses no request: a `--from-answer` start that finds a yielding loop's flock held (it touches `.rerun` and exits 0), followed by the loop's yield stop, leaves a drive request present after the loop exits. A test fails if the yield stop writes the request before releasing its locks and a sweep in between spends it, or if the loop writes nothing at the yield stop.
- [ ] A loop that ends normally with no yield and no interactive holder leaves no drive request (a test fails if the request is written unconditionally).
- [ ] (respec 1) `request_loop` leaves a project's request file in place and calls `start_drive` zero times while a live interactive manager holds the project, and also while a live yield request exists with the lock held by a drive loop or free; a later sweep, once the lock is released (or lapses) and no yield request is live, removes it and starts exactly one drive. A mutation that checks the lock after removing the request, that treats any holder (not only interactive) as blocking, or that ignores the yield request fails a test: a drive-loop holder case with no yield request starts the drive as today.
- [ ] (respec 1) A `lock.sh status` failure or unparsable output, or a `yield-requested` exit other than 0 or 3, does not block the request: it is taken and started once, and the failure is logged.
- [ ] (respec 1) The chain across the bot and the loop is verified in two halves joined at the request path, and the tests say so: the loop half is the first criterion's acceptance case (the real loop's held-interactive exit leaves the file at the path `drive_request_path` returns); the bot half is a `RequestLoopTest` case with a real `lock.sh` interactive holder in a temp state dir, the real `take_request`, and a stub `start_drive` that leaves the request at that path again (standing in for the loop's held-interactive exit): a sweep with the lock free takes the request, the interactive lock is then taken, the stub re-leaves the request, sweeps while the holder is live start nothing, and after `lock.sh release` one sweep starts exactly one drive. A test fails if a sweep starts a drive while the holder is live or none starts after the release.
- [ ] A request left by the loop for the same project twice leaves one request file, not two (atomic replace, same path).
- [ ] (respec 3) A lean loop resumes lean: a `--lean` loop's request, at the held-interactive exit and at each yield stop, carries `lean=yes`, and a loop without `--lean` writes none. `take_request` starts a request with `lean=yes` with `--lean` and `--from-answer`, and one without it (including unparsable content) with `--from-answer` alone. A test fails if the yield stop of a `--lean` loop leaves a request the bot would start as a full drive, or if a request without `lean=yes` starts lean.
- [ ] (respec 3) A full request is never downgraded: a `--lean` loop that defers or yields while a request without `lean=yes` is present leaves that request's content unchanged and exits as a successful deferral, and a loop without `--lean` that defers or yields while a `lean=yes` request is present replaces it with one without the field. A test fails if the lean write replaces an existing request (a plain replace in place of the no-clobber create), or if the full write keeps the lean one.
- [ ] (respec 3) A failed request write is reported: when the write at the held-interactive exit or a yield stop fails, the loop prints a stderr line naming the request path and exits non-zero. A test fails if the failure exits without that line.
- [ ] The `docs/guide.md` sections named in Scope state that the drive resumes after the interactive manager releases, and no statement there says an answer or request is dropped, or waits for the next start, while an interactive manager holds or waits for the project. (respec 3) Review reads that the guide and the `drive-loop.sh` header say a lean drive resumes lean and a waiting full request wins, and that no sentence says a stopped drive resumes in a mode other than the one it ran in.
- [ ] No INVARIANTS.md regressions; the pre-existing flock-held `--from-answer` case (touches `.rerun`, exit 0) and the unit and acceptance suites pass.

## Open questions

none

## Re-spec 1 - 2026-11-28

- Underspecified: the yield stops wrote the request while the loop still held its locks, so a sweep in that window (seeing a `drive` holder) could spend it on a start that exits at the flock; the bot-to-loop chain had no stated test.
- Changed: the loop writes the request only after releasing its flock and manager lock at all three exits; `take_request` also defers while a live yield request exists; new criteria for the release ordering and the yield window; status-failure criterion covers `yield-requested`; the chain is stated as two halves joined at the request path, with the `RequestLoopTest` case named; existing `RequestLoopTest` cases stay hermetic.
- Branch work: none exists for this ticket.

## Re-spec 2 - 2026-11-29

- Underspecified: the held-interactive exit kept the stdout line claiming the manager routes the answer, false once the drive is deferred.
- Changed: Scope states the interactive-holder line says the drive is deferred and names the holder, non-interactive line unchanged; first criterion asserts it.
- Branch work: none exists for this ticket.

## Re-spec 3 - 2026-11-29

- Underspecified: the request format was pinned to `control.py`'s `at=`/`source=` lines, so a `--lean` loop that yielded or deferred resumed as a full drive (the bot always starts `--from-answer` alone); a failed request write exited silently under `set -e`.
- Changed: a `--lean` loop's request carries `lean=yes` and is created no-clobber so a full request is never downgraded; `take_request` adds `--lean` for it; a failed write prints a stderr line and exits non-zero; header, guide, and `request_source` docstring sentences cover the lean case; three new criteria.
- Branch work: tip 8183806 stands (lock ordering, `take_request` holds, the deferred line, guide and header edits, and their tests); it gains the lean field and read, the no-clobber lean create, the failure line, and their tests.

## Rework 1 - 2026-11-29 (review)

### Findings

- `bot/run.py:213-215`: `take_request` reads then deletes by name; a full request landing between them is deleted and the old lean content is started. `docs/guide.md:493-494`: a hand-started `--lean` loop that meets an interactive holder exits 1 and leaves no request, so "meets" is untrue. Source: reports/ENG-178-review-12.md (tip 73a1daf).

### Required fixes

- [x] bot/run.py:213-215 - Take the request atomically before reading it: `os.rename(path, taken)` to a private name in the state dir (for example `f"{path}.{os.getpid()}.taken"`), return on `FileNotFoundError` as now, then read `taken` and remove it, so a full request that lands after the take stays at `path` for the next sweep. Add a `RequestLoopTest` case:
  - The request holds `lean=yes` content; assert that first.
  - Wrap `open` so that, once the request content has been read, a full request (`at=...\nsource=Discord\n`) is `os.replace`d onto `intake.drive_request_path(project)`.
  - Assert that the sweep started `("--from-answer", "--lean")`, and that afterwards the path still holds the full content: before 1 file, after 1 file with the full content.
  - Then assert that one more sweep starts `("--from-answer",)`.
  - As written the case fails at run.py:215, which removes the full request: after the sweep, 0 files.
- [x] docs/guide.md:493-494 - (text) Replace "A lean drive that stops for, or meets, an interactive manager resumes lean: its drive request carries `lean=yes`, and the bot starts it with `--lean`." with "A lean drive that stops for an interactive session waiting for the lock, or that the bot starts while an interactive manager holds the project, resumes lean: its drive request carries `lean=yes`, and the bot starts it with `--lean`." Keep the following sentence unchanged.

