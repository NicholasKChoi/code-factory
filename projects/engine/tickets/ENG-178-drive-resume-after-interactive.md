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
- **LOC estimate**: 70 (`scripts/drive-loop.sh` request write at the held-lock exit and at both yield stops about 25; `bot/run.py` `take_request` lock check about 30; doc comments and guide text excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #237; BACKLOG.md item "GitHub issue #237: the drive is not resumed after an interactive manager releases the lock"; discovery/standalone-2026-11-28-1.md item 1

## Context

An owner answer that reaches `drive-loop.sh --from-answer` while an interactive manager holds the project lock is dropped: the script prints "it routes the answer before it ends" and exits 0, leaving no marker, and a non-drive interactive mode (retro, milestone) ends without running the gates, so the unblocked work sits idle until a later answer or a bot restart. The same gap exists when a loop ends at `yield-requested` ("stopped before pass N: an interactive session is waiting for the manager lock"): nothing restarts the drive after that session releases. The fix must keep the answer's drive pending until the lock is free, without a second manager ever starting beside the interactive one.

### Cause

`scripts/drive-loop.sh`, the manager-lock acquire block (`if ! held=$(bash "$lock_sh" acquire "$project" drive-loop)`): under `--from-answer` it exits 0 and writes nothing, while the `.rerun` marker only helps a loop that already runs. The two yield stops (before pass 1, and at the top of the pass loop; `yielded=1`) skip the clean-exit rerun check by design and also write nothing. `bot/run.py` `take_request` removes a drive request before starting the drive, so even a request written by `control.py` is spent by a start that then exits at the held lock (design M2, "Interactive manager takes the lock between the request and the bot's start"). Nothing in the bot, `lock.sh release`, or the loop re-checks for deferred work after an interactive release.

### Evidence

Issue #237 quotes `~/.local/state/code-factory/drive-loop.log`: a loop stopped before pass 2 for a waiting interactive session, a later `--from-answer` start printed "a manager is already running ... interactive manager (...), mode retro", the retro session released at about 12:00, and no drive started although `next.sh` picked `run` with `forced: yes`. `tests/acceptance/test_drive_loop.py` covers the flock-held `--from-answer` start (`.rerun` touched) and the yield stops (nothing run), but no test starts `--from-answer` with the manager lock held by an interactive holder, and none asserts what remains after a yield stop, so neither gap was caught. `bot/tests/test_discord.py` `RequestLoopTest` never holds a manager lock.

### Ruled out

`lock.sh` is correct as it stands: `acquire` returns `HELD interactive ...` (exit 3) and `status` prints the holder's `kind`; the lease lapses when the interactive session dies, so a request waiting on a dead session does not wait forever. `control.py drive` already refuses while an interactive manager holds the project (exit 3), so only the bot-start paths (`answered_in`, a request from `file`, boot drives) and the yield stops lose work.

Docs: `docs/guide.md` Answering questions from Discord (drive requests and `/drive`), `docs/guide.md` Manager locks and the footer label (the yield sentence)

## Scope

- `scripts/drive-loop.sh`: when the manager-lock acquire is refused under `--from-answer` and the holder is interactive (the `HELD interactive ...` line), leave a deferred drive request, the file `control.py` `write_request` writes (`bot/intake.py` `drive_request_path`: `drive-<key>.request` in the state dir, key the first 16 hex digits of the sha1 of the project's real path, which the script already computes as `key`), written atomically with a source naming the loop, before the exit 0. A holder that is not interactive keeps today's exit. At both yield stops (the one before pass 1 and the one at the top of the pass loop) leave the same request before the loop's locks are released, so the interactive session that is waiting takes the lock and the request waits behind it. Update the header comment's statements of these exits.
- `bot/run.py` `take_request`: before it removes a project's request, read the project's manager lock with `lock.sh status <project>` (the call `control.py` `lock_holder` makes); when a live interactive manager holds the project, leave the request file in place and start nothing, and take it on a later sweep once the lock is free or held by a drive loop. A failed or unparsable status read does not block: the request is taken and started as today, which is safe because `drive-loop.sh` re-leaves the request when it finds an interactive holder. The `covered` (boot drive) rule is unchanged. Update the module docstring's request sentence.
- Search for other starts of `drive-loop.sh` that would drop an answer the same way: `bot/run.py` `answered_in` and `start_boot_drives` both start with `--from-answer`, so they are covered by the `drive-loop.sh` change; no other caller exists (`grep` of `bot/`, `scripts/`, `commands/` found only these and `control.py`'s request).
- Docs made untrue: `docs/guide.md` states that a drive request is taken by the bot within seconds and that `/drive` is refused while an interactive manager holds the project (Answering questions from Discord), and that the loop ends before its next pass when an interactive session waits (Manager locks and the footer label, and the discovery paragraph near the yield sentence); each gains the rule that the drive is deferred and resumes after the interactive manager releases. `scripts/control.py` module docstring ("A request is a file ... left for the question bot") and `commands/drive.md` / `commands/file.md` only if a sentence there says an answer or request is spent when an interactive manager holds the project (the search found none; edit none otherwise).
- Tests (rule): add acceptance cases in `tests/acceptance/test_drive_loop.py` for the loop side and cases in `bot/tests/test_discord.py` (`RequestLoopTest`) for the sweep. Any existing test that pins the old behavior (a held-interactive `--from-answer` exit that leaves no file, a request removed whatever the lock) gets the new expected value; any other test keeps its assertions.

**Out of scope:** `lock.sh` (no release hook, no change to acquire, status, or yield); starting a drive from `lock.sh release`; changing `control.py drive`'s refusal; the state-dir design doc `design/M2.md` row for the interactive-takes-lock race (designer-owned); retrying a drive whose loop failed for another reason.

## Diagrams

```mermaid
sequenceDiagram
    participant Bot as bot/run.py request_loop
    participant DL as drive-loop.sh
    participant Lock as lock.sh (manager lock)
    participant Req as drive-key.request (state dir)
    Note over Bot,Req: read phase
    Bot->>Lock: status project
    Lock-->>Bot: interactive holder or none
    Note over Bot,Req: act phase
    alt interactive holder live
        Bot->>Req: leave it in place, start nothing
    else lock free or a drive loop
        Bot->>Req: remove
        Bot->>DL: start --from-answer
        DL->>Lock: acquire
        alt refused, interactive holder (race, or answer path)
            DL->>Req: write request
        else acquired
            DL->>DL: debounce, passes
        end
    end
    Note over DL,Req: record phase: yield stop also writes the request before releasing the lock
    Bot->>Req: next 5 s sweep finds it; lock free now so it is taken and started
```

## Acceptance criteria

- [ ] A regression test starts `drive-loop.sh --from-answer` with the manager lock held by a live interactive holder: it exits 0, starts no claude session or pass, and leaves a drive request in the state dir keyed as `drive_request_path` keys it (the test asserts the path `bot/intake.py` returns, so a different key fails). At the base no request exists. A holder of kind `drive` is a second case that leaves no request.
- [ ] A regression test ends a loop at each yield stop (a live yield request before pass 1, and one that appears before a later pass): the loop exits 0 with a drive request present afterwards, where the base leaves none.
- [ ] A loop that ends normally with no yield and no interactive holder leaves no drive request (a test fails if the request is written unconditionally).
- [ ] `request_loop` leaves a project's request file in place and calls `start_drive` zero times while a live interactive manager holds the project; a later sweep, after the lock is released (or lapses), removes it and starts exactly one drive. A mutation that checks the lock after removing the request, or that treats any holder (not only interactive) as blocking, fails a test: a drive-loop holder case starts the drive as today.
- [ ] A `lock.sh status` failure or unparsable output does not block the request: it is taken and started once, and the failure is logged.
- [ ] The race stays closed end to end: with a request taken while the lock is free and the interactive lock appearing before the loop's acquire, the loop's held-interactive exit re-leaves the request, so the request exists after the sequence (covered by the first criterion's case) and the bot starts a drive after the release.
- [ ] A request left by the loop for the same project twice leaves one request file, not two (atomic replace, same path).
- [ ] The `docs/guide.md` sections named in Scope state that the drive resumes after the interactive manager releases, and no statement there says an answer or request is dropped while an interactive manager holds the project.
- [ ] No INVARIANTS.md regressions; the pre-existing flock-held `--from-answer` case (touches `.rerun`, exit 0) and the unit and acceptance suites pass.

## Open questions

none
