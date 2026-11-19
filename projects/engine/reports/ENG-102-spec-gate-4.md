# ENG-102 spec gate (round 4)

Verdict: READY

Read at `origin/main` after `git fetch`. ENG-100 and ENG-101 are not integrated, so their tickets and `design/M2.md` stood in as the dependency end state. `ticket-lint.py` printed no errors or warnings (rc 0).

## Round 2 gap, closed

The startup order was left to a reviewer's reading. The ticket now moves everything past the reconnect guard into one module-level coroutine. A stubbed call-order criterion covers it: `write_alive` first, then the slash sync, then each board's sync start, then `start_boot_drives`, then the request loop with exactly the returned set. It also covers a slash sync that raises, and the discovery loop starting after the boot drives. `write_alive` is stated to run after the guard, once per process. The three round 2 notes are folded in: `write_alive` failure, `run_control` awaiting the killed child, and the shared state dir as an unverified assumption.

## Checks

1. Grounded scope: `slash.install`, `on_filed`, `run.filed`, `run.drive_on_answer`, `start_boot_drives`, `answered_in`, `discovery_projects`, `run.DRIVE`, `run.STATE_DIR`, `SlashTest`, `BootDriveTest`, and `DriveHookTest` all exist at base as described. The `CONTROL`, `run_control`, `write_alive`, `request_loop`, and `REQUEST_CHECK` additions are marked new.
2. Criteria are observable. None greps code. No stale counts. The closed command list is the design's own set. Existing tests that pin old behavior are named by rule (`SlashTest`'s `on_filed` and "files each kind", "Already in the backlog"), and the others keep their assertions. `DriveHookTest` and `BootDriveTest` set `run.STATE_DIR`, which stays.
3. Open questions: none.
4. Invariant "No owner answer is lost" (`bot/**`) is named, and no criterion contradicts it.
5. Contracts match design M2 (the `slash.py` and `run.py` changes, the heartbeat, and the `request_loop` Behavior rules), and ENG-100's CLI form `control.py <PROJECT_DIR> file|drive ... --source`.
6. Dependencies are stated. The estimate of 175 LOC is under the limit.
7. The diagram is present and consistent.
8. Decisions: consistent with the design. Questions 6 and 7 are recorded as adopted.
9. On merge: `none`.
10. Risk `high` is right: `bot/**` carries the answer invariant, and the ordering is on the critical path.
11. Docs: the guide paragraph and `SLASH` node, the README sentence, the `run.py`, `slash.py`, and `intake.py` docstrings, and the CHANGELOG are in Scope. The `commands/manage.md` line 248 is ENG-103's per the design.
12. Input validation: the request file has two keys and is local state, so a hand parse is fine.
13. Quoted names and messages match the base code. `control.py timed out` and exit 124 match the design.
14. No overlap. ENG-103 edits other paragraphs.
15. Unverified assumptions list the discord.py defer and followup behavior, the subprocess kill, the `control.py` exit codes, and the shared state dir.
16. Hotspots, each with a failing test:
    - remove-before-start (`start_drive` asserts the file is gone);
    - `booted` on the first sweep only;
    - one project's error stopping the others;
    - startup order and the `booted` hand-off;
    - owner check and `resolve` before `defer`;
    - the heartbeat's `realpath` and bot-serves rule.

## Notes (non-blocking)

- Scope says a request path that is a directory is `log.exception`'d, but the sweep's "is a regular file" check skips a directory silently. The criterion only needs the loop to continue, so either behavior passes. An unreadable file does raise and is logged. The implementer can drop "a directory" from the logged cases.
- The reconnect guard (`if router.syncs: return`) stays in the closure `on_ready` and no test reaches it. It is unchanged code, so this is not a new hotspot.
- A symlinked and a real board for one project have different `dirname` values. The sweep still starts once, because the request path resolves to one file and the first sweep removes it. `start_boot_drives` dedupes by the unresolved dirname, as today.
