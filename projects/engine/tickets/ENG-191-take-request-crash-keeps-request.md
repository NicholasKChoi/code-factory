# ENG-191: Keep a drive request across a bot crash in take_request, and make RequestLoopTest selectable by name

- **Type**: Bug
- **Component**: bot
- **Milestone**: none
- **Priority**: medium
- **Risk**: high
  <!-- strongModelTriggers: changes behavior the "No owner answer is lost" invariant guards (a drive request is the work an answer unblocks), and the order of rename, read, remove, and start in a sweep. No criticalPaths entry. -->
- **Invariants**: No owner answer is lost (`bot/**`: a drive request spent by a crash is the answer's work dropped); Rules agree across agents (none of `agents/`, `commands/`, `pipelines/`, `references/` states the request's crash behavior); Merging stays gated (the change starts no PR step); Plugin paths stay portable (no prompt edited)
- **Unverified assumptions**: `os.kill(pid, 0)` raises `PermissionError` (EPERM) for a running process the bot's user cannot signal (`RequestLoopTest.test_a_leftover_of_a_running_process_is_left_alone` fakes it with a patched `os.kill`)
- **LOC estimate**: 40 (`bot/run.py` `take_request` and the recovery of a leftover taken file, about 30; the test class's per-test wrapper binding about 10; tests and docstrings excluded)
- **Depends on**: ENG-178
- **On merge**: none
- **Source**: BACKLOG.md item "[follow-up ENG-178] `bot/run.py` `take_request` renames the request to `<path>.<pid>.taken` ..."; reports/ENG-178-implementer-13.md

## Context

ENG-178 made `take_request` rename a drive request to `<path>.<pid>.taken` before reading it, so a request replaced by name during the read is not removed unread. A bot that dies between the rename and the `os.remove` leaves the `.taken` file, which nothing reads, so the request is lost; before ENG-178 the same crash left it at its path to be taken on the next start. Separately, `python3 -m unittest test_discord.RequestLoopTest.<test>` errors instead of running the test.

### Cause

`bot/run.py` `take_request` (end state from ENG-178): the rename moves the only copy of the request to a name that no sweep ever looks at (`request_loop` reads only `intake.drive_request_path`), and only the same call removes it, so a crash in that window has no recovery path. `bot/tests/test_discord.py` `RequestLoopTest.__init__` replaces each async test method on the instance with a plain function (`setattr(self, methodName, self.quiescent(body))`), not a bound method; the loader, resolving a dotted `Class.method` name, sees an instance attribute that is a plain function, falls through to calling the class's function with no `self`, and raises `TypeError: ... missing 1 required positional argument: 'self'`. Discovery with `-k` builds each instance through a different path and works, which is why the suite never failed.

### Evidence

Reproduced at the ENG-178 tip: `python3 -m unittest test_discord.RequestLoopTest.test_an_unserved_request_is_left_alone` in `bot/tests` raises the `TypeError` above, with or without `discord` installed, while `discover -k <name>` runs the test. No test places a leftover taken file or starts a test by dotted name, and the ENG-178 tests kill nothing mid-take, so neither defect was caught.

### Ruled out

The rename itself is needed: reading then removing by name can delete a newer request that replaced the path between the two calls (ENG-178's lean-versus-full precedence), so the fix keeps the rename-before-read order and adds recovery rather than going back to read-then-remove.

Docs: `docs/guide.md` Answering questions from Discord (the drive request paragraphs)

## Scope

- `bot/run.py` `take_request` and `request_loop`: a `<request path>.<pid>.taken` file left by a bot process that is no longer running is not lost. On a sweep, before taking the project's request at its path, the bot recovers such a leftover for a served project so that its request is acted on exactly as a request at the path would be (the same interactive-hold and yield checks, the `covered` rule, the `lean=yes` read, removal before the start). Rules the implementer works the mechanism around:
  - A taken file whose pid is this bot process, or any live process, is left alone: it is a take in progress. A pid the bot cannot signal (`PermissionError` from `os.kill(pid, 0)`) counts as live. A filename whose pid part does not parse as a pid (for example `request.abc.taken`) is not treated as a leftover: it is skipped (logged), and the sweep goes on.
  - The claim of a leftover is atomic: the recoverer renames it to a taken name of its own pid before reading it, so two bots recovering one leftover cannot both act on it; a recovered file that the recoverer itself leaves by dying is a leftover named for the recoverer's pid and is recovered the same way.
  - After a sweep (and a following one) in either precedence direction, no taken file or request remains and one drive was started.
  - When a request is also present at the path (a newer one landed after the crash), the newer request is not overwritten or downgraded: a full request is not replaced by a leftover lean one, and a leftover full request is not lost behind a newer lean one; the existing precedence (a request without `lean=yes` is a full drive and supersedes a lean one) decides. Not more than one drive starts for the two.
  - When the take must wait (interactive manager holds the lock, yield request live), the leftover stays recoverable (it, or the request restored from it, survives to a later sweep).
  - An unserved project's leftover is not touched, as an unserved project's request is not.
  - A leftover that cannot be read or restored is logged and does not stop the sweep for other projects.
- `bot/tests/test_discord.py` `RequestLoopTest.__init__`: bind each wrapped async test method to the instance as a method, so a dotted-name run resolves it. Every other test class that wraps methods on the instance the same way gets the same fix (the search of `bot/tests` and `tests` found only `RequestLoopTest`).
- Docs made untrue: the `bot/run.py` module docstring and `request_loop` / `take_request` docstrings state when a request is taken and removed; they gain the recovery rule. The `docs/guide.md` drive request paragraphs state that the bot picks a request up within seconds; `docs/guide.md` lines for the drive request paragraph gain one sentence that a request taken by a bot that dies mid-take is picked up again on a later sweep (search of `docs/`, `README.md`, `commands/`, `agents/` for `.taken` found nothing).
- Tests (rule): a test of the changed behavior gets the new expected value; any other existing `RequestLoopTest` case keeps its assertions. New cases in `bot/tests/test_discord.py` (`RequestLoopTest`) for the recovery and the dotted-name selection.

**Out of scope:** reverting the rename-before-read; a crash after the request is removed but before the drive starts (the request is dropped by design: it starts at most once); `scripts/drive-loop.sh`, `control.py`, and `lock.sh`.

## Diagrams

```mermaid
stateDiagram-v2
    [*] --> Pending: request at path
    Pending --> Waiting: interactive holds or yield live (stays at path)
    Waiting --> Pending: later sweep
    Pending --> Taken: rename to path.pid.taken
    Taken --> Removed: read, then remove
    Taken --> Leftover: bot dies here
    Leftover --> Taken: later sweep, pid not running (recovered)
    Removed --> Started: start_drive once
    Removed --> [*]: start failure drops it (as today)
    Started --> [*]
```

## Acceptance criteria

- [ ] A `.taken` file for a project's drive request, named for a pid that is not running, is acted on by the next sweep: the drive for that project starts exactly once with the flags its content calls for (`--from-answer`, plus `--lean` for `lean=yes`), and no taken file or request remains afterwards. A test fails at the base, where the leftover is never read.
- [ ] A leftover whose pid is a running process (the test uses the test process's own pid) is not started or removed by a sweep.
- [ ] With a leftover and a newer request both present, one sweep starts at most one drive and the precedence decides the flags: a full request beats a lean one in either role (leftover full with newer lean starts full; leftover lean with newer full starts full). A test fails if either direction downgrades to lean or starts two drives.
- [ ] A leftover for a project whose request must wait (an interactive manager holds the lock, or a yield request is live) starts nothing, and a later sweep, once the hold ends, starts the drive once; a test fails if the leftover is deleted while waiting.
- [ ] (respec 1) After the sweep and a following sweep, in each direction (leftover lean with newer full; leftover full with newer lean), no taken file or request remains and the drive count is 1; a test fails if the losing one survives and starts a second drive. A leftover that is still waiting (previous criterion) survives byte-identical or as a restored request.
- [ ] (respec 1) A leftover whose pid the bot cannot signal (`os.kill` raises `PermissionError`) is left alone as live; a test fails if it is recovered.
- [ ] (respec 1) A taken file whose name does not parse as a pid is not started or removed, and the sweep still takes another project's request; a test fails if it stops the sweep.
- [ ] (respec 1) Two concurrent recoveries of one leftover start one drive; a test fails if both act on it. A crash during recovery (the recovered file is a leftover named for the recoverer's pid, whose process is gone) is recovered by a later sweep and starts one drive.
- [ ] A leftover for a project the bot does not serve is left in place.
- [ ] A leftover that cannot be read is logged at error level and the sweep still takes another project's request.
- [ ] Selecting a `RequestLoopTest` method by dotted name (`python3 -m unittest test_discord.RequestLoopTest.<method>`, run from `bot/tests`) runs the test and exits 0 where it exits non-zero at the base; a test runs that command as a subprocess for one method, with `discord` importable (the dotted-name failure does not depend on the import). Existing tests keep their assertions. (respec 1)
- [ ] (rework 1) A path read that raises something other than `FileNotFoundError` (a request at the path with mode 0) leaves every dead leftover at its own name, so a later sweep recovers it; with a dead-pid lean leftover plus such a request, `run_loop([b], sweeps=2)` starts one `("--from-answer", "--lean")` drive. A test fails if the leftovers are removed before the path is taken.
- [ ] (rework 2) A request at the path whose read raises something other than `FileNotFoundError` (mode 0) stays at the path under its own name across sweeps, and is not replaced by a recovered leftover; with a dead-pid lean leftover plus such a full request, `run_loop([b], sweeps=2)` starts one `("--from-answer", "--lean")` drive and leaves only the request at the path. A test fails if the request is moved to a taken name or replaced.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-29

- Underspecified: end state after a precedence-resolved recovery, the pid-liveness edge cases and claim atomicity, the guide.md decision, and the `discord` clause of the subprocess criterion.
- Changed: Scope bullets for unsignalable and malformed pids, atomic claim, and the end state; the guide.md sentence is now required; criteria added; the subprocess criterion drops the without-`discord` clause.
- Branch work: none yet (ticket not started).

## Rework 1 - 2026-11-29 (review)

Source: reports/ENG-191-review-6.md; passed tips: none; bounced tip: 6438edbbbd6d916e7bba2f5aae81e0dd02ee89a9

### Findings

- bot/run.py:286: `take_request` removes every dead leftover before taking the path's request; a path read that raises other than `FileNotFoundError` escapes after the leftovers are gone, losing them.

### Required fixes

- [x] bot/run.py:286 - Take the request at the path before recovering the leftovers (`texts = [take(path, taken), *(recover(leftover, taken) for leftover in dead)]`), so a path read that raises leaves every leftover at its own name to be recovered on the next sweep. Add a `RequestLoopTest` case: a dead-pid `LEAN_REQUEST` leftover plus a request at the path with `os.chmod(path, 0)`; run `run_loop([b], sweeps=2)` then `stop_loop()`; assert `[s[2] for s in self.starts] == [("--from-answer", "--lean")]`.

## Rework 2 - 2026-11-29 (review)

Source: reports/ENG-191-review-8.md; passed tips: none; bounced tip: 78c7dd48c1618c7c7423709dae888902c512e94f

### Required fixes

- [x] bot/run.py:239 - In `take`, on an `OSError` other than `FileNotFoundError` after the rename, put the file back at its source name without replacing a file there (`os.link(taken, source)` then `os.remove(taken)`, logged if that fails). In `take_request` (run.py:286), log a failed path take with `log.exception` and still recover the dead leftovers in the same sweep. In td:1090, bind `path = self.request(b)` and add `self.assertEqual(self.request_files(b), [os.path.basename(path)])` after the starts assertion. It is `[]` at the current tip (the leftover's rename replaces the stranded request) and the request's name alone after the fix. It fails when the put-back in `take` is deleted.
