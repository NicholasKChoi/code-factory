# ENG-059 spec gate 1

Verdict: NEEDS_SPEC

Read at origin/main: bot/run.py, bot/tests/test_discord.py, scripts/drive-loop.sh, docs/guide.md, INVARIANTS.md.

## Gaps

1. Acceptance criteria 1-3 (the boot-start tests) vs Scope - `on_ready` is a closure inside `main()` that needs a live `discord.Client`, and no test in `bot/tests` touches it (grep confirms). The ticket says the tests must fail "if the start sits outside the guard" and "if the start is per repo", but it never says to extract a testable seam. The LOC line says "in `on_ready` or a helper beside `discovery_loop`". An implementer would guess. Proposed fix: Scope requires a module-level async helper (for example one taking `boards` and returning after attempting every project) that `on_ready` calls once. It iterates boards, de-duplicates by project dir (not by state dir), skips projects without `driveOnAnswer`, catches and logs per-project exceptions, and calls `start_drive(project, "boot", "--from-answer")`. Tests drive that helper with the `DriveHookTest` stub-script pattern. The reconnect criterion is then testable only by the helper being called from inside the `if router.syncs: return` guard. Rewrite criterion 2 as a review check that the call sits after that guard, or extract the guard too. Say which.

2. Criterion 3, test for a failing project - to fail one project, the test has to make `start_drive` raise (monkeypatch `run.start_drive`, or point `run.STATE_DIR` at an unwritable path). The ticket does not say which. Name it: "patch `run.start_drive` to raise for the first project; the second project is still started". The criterion also lists "watchers and `discovery_loop` from starting"; that holds only if the helper is wrapped per project, or placed so an exception cannot escape `on_ready`. State that no exception escapes the helper.

3. Criterion 4 - "does not error the bot or the loop" cannot be observed by a test, because the bot only spawns a subprocess and the stub fakes it. The ticket admits this under Unverified assumptions. Rewrite it as a property of the code: the boot start passes `--from-answer` (assert the stub receives `--from-answer <project>`), and the already-running behavior is listed as unverified. Delete the unobservable half.

4. Criterion 5 - "says it is a boot start" has no checkable form. Rewrite it: "the `why` passed to `start_drive`, which is written to `drive-loop.log`, contains the word `boot`, and differs from the `answer <id>`, `/<kind> filed`, and `discovery due` reasons." A test can read the stub's log.

5. Scope, the "Docs made untrue" bullet (minor) - the docs that become untrue are `docs/guide.md` line 210 ("the question bot checks hourly and starts a drive...") and the driveOnAnswer paragraph near line 330 ("Each answer then starts `scripts/drive-loop.sh`"). The ticket says the guide has a "flow diagram node for the hourly check" (`CRON`, line 81) and "discovery paragraph". The "Each answer then starts" sentence is not named, and the `bot/run.py` docstring today never says drives start only on answers. Name the guide paragraphs (discovery, driveOnAnswer, and the diagram) so the implementer does not miss one. For the docstring, require adding a sentence that the bot starts a pass at boot. Criterion 6 then reads "no longer says drives start only..." for text that never said so. Rewrite it as "guide.md and the docstring state that a start also happens at boot".

## Checks that passed

- `discovery_projects`, `drive_on_answer`, `start_drive`, `discovery_loop`, and the `if router.syncs:` guard exist as described. `drive_on_answer` is the right name.
- `drive-loop.sh` keys its lock by project path (sha1 of the project dir), so two projects that share a state dir are separate loops. `--from-answer` queues a rerun when the loop is running and exits 0 when a manager holds the lock; both confirmed at lines 49-70. The Unverified assumptions entry is accurate and covers the happy path.
- Risk standard is right: `bot/sync.py` is not touched, and the Sync path is unchanged. The invariant "No owner answer is lost" is named and not contradicted.
- No dependency, no throwaway overlap, On merge `none`. Diagram not required. No external input validation.
- No existing test depends on `on_ready` starting nothing. The "implementer searches" wording is fine, but this can be stated as found.

## Notes

- Boot start with `--from-answer` waits the 60s debounce before the first pass. Acceptable; mention it in the guide text.
- Boot start fires one pass per opted-in project even when nothing is waiting. The loop stops after one no-change pass, so the cost is one headless `claude` pass per project per restart. State this in the ticket as accepted.
