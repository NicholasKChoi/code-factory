# ENG-244 implementer report 4

- Ticket ENG-244, branch `eng-244-drive-end-lock-once`, tip `20746cdb1ecdf8250fe44f8332e0cd2fa5aac65f`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-244-drive-end-lock-once`
- Base: `origin/main` (1dbdacd), fresh checkout (no pre-call record or own-commit check needed).

## Files touched

- `scripts/drive-end.py`: `LOCK_TIMEOUT = 30` next to `OLD_SECONDS`; `live_locks` passes it and turns `TimeoutExpired` into a `DriveEndError` naming the project and the timeout; new `LockReader` (per-project cache that stores a failure and re-raises it); `end_of` and `live_drive_lock` take a reader; `summarize(log, board=None, locks=None)`; `drive_stopped` shares one reader between `summarize` and its own check; module docstring updated.
- `bot/run.py`: `drive_end_sweep` creates one `drive_end.LockReader()` per call and passes it to every `summarize`; docstring says so.
- `tests/acceptance/test_drive_end.py`: `plugin_copy` helper (scratch plugin tree with stub `lock.sh` that records calls), hung-lock test, `LockReaderTest`, footer once-per-project test.
- `tests/acceptance/test_drive_end_sweep.py`: driver stub `summarize(log, board=None, locks=None)` forwards `locks`; `live_locks` wrapped to count reads; `LockReadTest`.
- `docs/guide.md` not changed: its "fails or is slow" sentence is about the footer hook and stays true; no statement there says the lock is read per log.

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p 'test_drive_end*.py'`: 68 OK (45 + 23).
- `commands.unit` (`bot/tests`): OK (160, 63 skipped locally: no discord.py).
- `test_allow_coverage.py`, `test_load_budget.py`: OK.
- Invariants encoded: one lock read per project per sweep and per footer project; none when no log needs it; read again in the next sweep; failure and timeout re-raised for every log and never taken as an empty lock list; no-arg `summarize` unchanged; the hung `lock.sh` exits 1 with no `end`.
- Acceptance spec files added or edited: none under the `acceptanceHarness` sense beyond these existing acceptance modules, which were run whole-file as above (the implementer's single-file form is `python3 -m unittest discover -s tests/acceptance -p test_drive_end.py`; no `acceptanceSetup` is set).

## Pre-existing tests edited

- `tests/acceptance/test_drive_end_sweep.py` DRIVER stub `summarize`: now `summarize(log, board=None, locks=None)` and forwards `locks` to the real one. Allowed by the ticket's Tests bullet. No assertion changed.

## Doc claims

- `scripts/drive-end.py` docstring: "`lock.sh status` is run only in the second case, and a caller summarizing several logs passes one LockReader so it runs at most once per project." True: `end_of` calls `live_drive_lock` only after the ended and fresh checks; `LockReader.__call__`.
- "or the `lock.sh status` call failed or did not return within LOCK_TIMEOUT seconds": `live_locks`.
- "read once per project" (footer): `drive_stopped`.
- "LockReader (`locks`: ... a failed or timed-out read is kept and raised again, never read as no locks)": `LockReader.__call__`.
- `bot/run.py` `drive_end_sweep`: "The lock is read at most once per call, and only when a log needs it; a failed or timed-out read fails every log that needed it." True: reader created per call; the error is cached and each `summarize` re-raises it into the `except Exception` path.
- Comment `LOCK_TIMEOUT = 30  # seconds; lock.sh waits on a mutex that a stuck holder can keep`.

## Pinned outputs

None.

## Bug regression at base (`origin/main` 1dbdacd, scratch `regress-ENG-244`, removed)

Command: the new tests copied in, `python3 -m unittest test_drive_end.EndTest.<hung> test_drive_end.FooterTest.<once> test_drive_end_sweep.LockReadTest`. Six failures, each on its own assertion:

- hung lock (variant `sleep 3`, no constant to lower at base): `test_drive_end.py:243` `(0, 'end: interrupted...') != (1, '')`.
- footer: `test_drive_end.py:518` call list differs (base reads the lock twice for `down`, and by unresolved path).
- sweep tests: `:382` `0 != 4`, `:389`, `:397`, `:404`. At base these fail partly because the real `summarize` rejects the new `locks` argument the stub forwards, so the count tests do not isolate the per-log read count there. The per-log call count is isolated by the mutation `no locks arg` below.

## Mutation checks

Run from `mutation-items.sh` at tip: `at 20746cdb1ecdf8250fe44f8332e0cd2fa5aac65f c90044c90f050a64`.

Ran in the `mutate-eng-244` scratch (no dependencies to install; stdlib only, no codegen). `tree-record.sh` of the task checkout before and after: status listing empty, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times (equal). The scratch was recreated after each test edit, so the final table rows were re-run at the final tip, except those noted.

| Item | Break | Failing line |
|------|-------|--------------|
| tests/acceptance/test_drive_end.py:121 | `LOCK_TIMEOUT = 30` -> `31` in script | test_drive_end.py:121 |
| tests/acceptance/test_drive_end.py:237 | test: `timeout=LOCK_TIMEOUT` -> `timeout=None` (claims: error not hang; never interrupted) | test_drive_end.py:242 |
| claim tests/acceptance/test_drive_end.py:237 "exit 1, no end printed" | `except TimeoutExpired: return []` | test_drive_end.py:243 |
| claim tests/acceptance/test_drive_end.py:237 "stderr names the lock call" | message starts `lock timeout` | test_drive_end.py:244 |
| claim tests/acceptance/test_drive_end.py:237 "names the timeout" | message drops the timeout | test_drive_end.py:245 |
| tests/acceptance/test_drive_end.py:242 | `timeout=None` | test_drive_end.py:242 |
| tests/acceptance/test_drive_end.py:243 | `return []` on timeout | test_drive_end.py:243 |
| tests/acceptance/test_drive_end.py:244 | message starts `lock timeout` | test_drive_end.py:244 |
| tests/acceptance/test_drive_end.py:245 | message drops the timeout | test_drive_end.py:245 |
| tests/acceptance/test_drive_end.py:254 | `if project not in self.reads` -> `if True` | test_drive_end.py:260 |
| claim tests/acceptance/test_drive_end.py:254 "reads once for several logs" | `if True` | test_drive_end.py:260 |
| claim tests/acceptance/test_drive_end.py:254 "no-arg summarize reads per call" | module-level cache as the default reader (rejected alternative) | test_drive_end.py:263 |
| tests/acceptance/test_drive_end.py:259 | `LockReader` returns `found or [drive-x]` | test_drive_end.py:259 |
| tests/acceptance/test_drive_end.py:260 | `if True` | test_drive_end.py:260 |
| tests/acceptance/test_drive_end.py:262 | default reader returns a `drive-` lock | test_drive_end.py:262 |
| tests/acceptance/test_drive_end.py:263 | module-level cache default | test_drive_end.py:263 |
| tests/acceptance/test_drive_end.py:265 | failure cached as `([], None)` | test_drive_end.py:269 |
| claim tests/acceptance/test_drive_end.py:265 "raised again for every log" | `except: raise` (no caching, fails the second log's read count) | test_drive_end.py:271 |
| claim tests/acceptance/test_drive_end.py:265 "never read as no locks" | failure cached as `([], None)` | test_drive_end.py:269 |
| tests/acceptance/test_drive_end.py:269 | failure cached as empty | test_drive_end.py:269 |
| tests/acceptance/test_drive_end.py:271 | `except: raise` | test_drive_end.py:271 |
| tests/acceptance/test_drive_end.py:508 | `summarize(logs[-1])` without the reader | test_drive_end.py:518 |
| claim tests/acceptance/test_drive_end.py:508 "once per project" | `live_locks(...)` instead of the reader | test_drive_end.py:518 |
| claim tests/acceptance/test_drive_end.py:508 "stopped label unchanged" | `drive_stopped` returns False | test_drive_end.py:516 |
| tests/acceptance/test_drive_end.py:516 | `drive_stopped` returns False | test_drive_end.py:516 |
| tests/acceptance/test_drive_end.py:518 | `locks(project)` unresolved path (symlinked factory dir) | test_drive_end.py:518 |
| tests/acceptance/test_drive_end_sweep.py:377 | summarize without `locks` | test_drive_end_sweep.py:382 |
| claim tests/acceptance/test_drive_end_sweep.py:377 "once per project, again next sweep" | reader shared across sweeps / dropped (see :382, :398) | test_drive_end_sweep.py:382 |
| tests/acceptance/test_drive_end_sweep.py:381 | reader line removed (NameError, logs not read) | test_drive_end_sweep.py:381 |
| tests/acceptance/test_drive_end_sweep.py:382 | summarize without `locks` | test_drive_end_sweep.py:382 |
| tests/acceptance/test_drive_end_sweep.py:384 | sweep pre-reads the lock | test_drive_end_sweep.py:390 |
| claim tests/acceptance/test_drive_end_sweep.py:384 "zero reads when no log needs it" | sweep pre-reads the lock | test_drive_end_sweep.py:390 |
| tests/acceptance/test_drive_end_sweep.py:389 | drop the ended-log skip (summarized 4) | test_drive_end_sweep.py:389 |
| tests/acceptance/test_drive_end_sweep.py:390 | sweep pre-reads the lock | test_drive_end_sweep.py:390 |
| tests/acceptance/test_drive_end_sweep.py:392 | reader shared across sweeps (module level, the rejected alternative) | test_drive_end_sweep.py:397 |
| claim tests/acceptance/test_drive_end_sweep.py:392 "read again after release" | shared reader | test_drive_end_sweep.py:397 |
| tests/acceptance/test_drive_end_sweep.py:397 | shared reader | test_drive_end_sweep.py:397 |
| tests/acceptance/test_drive_end_sweep.py:398 | `LockReader` never caches plus a second read per call | test_drive_end_sweep.py:398 |
| tests/acceptance/test_drive_end_sweep.py:400 | failure cached as empty | test_drive_end_sweep.py:405 |
| claim tests/acceptance/test_drive_end_sweep.py:400 "every log gets the error" | swallow the error without the log line | test_drive_end_sweep.py:407 |
| claim tests/acceptance/test_drive_end_sweep.py:400 "records nothing, posts nothing" | record set on error | test_drive_end_sweep.py:408 |
| tests/acceptance/test_drive_end_sweep.py:404 | `except: raise` (read per log) | test_drive_end_sweep.py:404 |
| tests/acceptance/test_drive_end_sweep.py:405 | failure cached as empty | test_drive_end_sweep.py:405 |
| tests/acceptance/test_drive_end_sweep.py:407 | swallow without the log line | test_drive_end_sweep.py:407 |
| tests/acceptance/test_drive_end_sweep.py:408 | record set on error | test_drive_end_sweep.py:408 |

Rows for the files' earlier lines were each run at the line shown; the sweep tests after line 398 and the footer assertions moved by one and three lines in later edits that dropped or added assertions, and their breaks were re-run at the final tip (the last scratch run). The remaining rows (121-271, 508-518, 377-398) were re-run at an earlier tip with identical test text; the check script below validates the hash at the final tip.

## Codegen, build, lint

- codegen, build: not set.
- lint (each part of `commands.lint`, run directly): `bash -n`, `py_compile`, `shellcheck -S warning`, `test_allow_coverage.py`, `test_load_budget.py`, `migration-check.sh`: all OK.

## Invariant check

- No owner answer is lost: `bot/run.py` change only shares a read; a failed read leaves the entry unrecorded, retried next sweep.
- Merging stays gated: no `gh` call added.
- `lock.sh` is untouched.

## Unverified assumptions

Ticket's field already lists the `subprocess.run(timeout=)` and grandchild-flock point. Added: none. The hung mutex holder is faked by a stub `lock.sh` that sleeps (`plugin_copy("sleep 30", timeout=1)`).

## Defects fixed in code this ticket changes

None beyond the ticket.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: 20746cdb1ecdf8250fe44f8332e0cd2fa5aac65f
