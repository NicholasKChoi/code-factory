# ENG-244 review 5

- Branch `eng-244-drive-end-lock-once`, tip `20746cdb1ecdf8250fe44f8332e0cd2fa5aac65f`, base `origin/main` (1dbdacd). Full review (first review, not delta mode).
- Scratch: `worktrees/review-eng-244-drive-end-lock-once` (removed after this report).

## Blocking findings

None.

## Acceptance criteria

1. Pass: hung `lock.sh` exits 1 with no `end`. `scripts/drive-end.py:100-104` passes `timeout=LOCK_TIMEOUT` and turns `TimeoutExpired` into a `DriveEndError` naming the project and the timeout. `classify` already maps `DriveEndError` to exit 1 with a `drive-end.py:` prefix. The test is `tests/acceptance/test_drive_end.py:237-245`: a stub that sleeps 30 s, `LOCK_TIMEOUT` lowered to 1, a bound on elapsed time, `(1, "")`, the stderr prefix, and the timeout named. Its base record fails at :243.
2. Pass: one read per project per sweep, and none when no log needs one. `bot/run.py:562` creates a `LockReader` per `drive_end_sweep` call and passes it at :570. Tests: `test_drive_end_sweep.py:377-382` (2 projects × 2 sweeps = 4 reads, against 10 per log) and :384-390 (`[]`). The per-log base behaviour is reproduced by the "summarize without `locks`" break, which fails at :382. See the note on the base record.
3. Pass: a failed read is never cached as no locks. `LockReader.__call__` (`drive-end.py:120-129`) stores the error and raises it again. In the bot, `except Exception` at `run.py:571` logs and `continue`s without recording. Tests: `test_drive_end_sweep.py:400-408` (1 read, no messages, each log logged as not read and left out of the record) and `test_drive_end.py:265-271`.
4. Pass: the lock is read again in the next sweep. The reader is local to each call. Test `test_drive_end_sweep.py:392-398`: the drive lock is acquired before sweep 1 and released before sweep 3. Exactly 1 message and 5 reads in 5 distinct sweeps. A reader shared across sweeps would keep the log `running` and post 0 messages.
5. Pass: the footer reads the lock once per project. `drive_stopped` (`drive-end.py:230-238`) shares one reader between `summarize` and `locks(os.path.realpath(project))`. The key matches `end_of`'s `dirname(dirname(realpath(log)))`. `lock.sh` resolves the path itself (`scripts/lock.sh:176`), so moving from the unresolved to the resolved path changes no result. Test `test_drive_end.py:508-519` goes through a symlinked factory dir and expects one call per project. Its base record fails at :518.
6. Pass: no-argument `summarize` is unchanged. `locks or live_locks` falls back to a direct read. `LockReader` defines no `__bool__` or `__len__`, so an instance is always truthy. The diff of `test_drive_end.py` adds lines only, and the one changed line in `test_drive_end_sweep.py` is the driver stub signature and its forwarding, which the ticket's Tests bullet allows. No assertion changed. `test_drive_end.py:254-263` also checks that calls without the argument read per call.
7. Pass: I read each doc and comment against the code.
   - Module docstring: the second-case rule plus the one-LockReader-per-project rule (true), the `LOCK_TIMEOUT` exit-1 case (true), the footer "read once per project" (true), and the Importable line's `summarize(log, board=None, locks=None)` and `LockReader` description (true).
   - `drive_end_sweep` docstring: "read at most once per call, and only when a log needs it; a failed or timed-out read fails every log that needed it" is true.
   - The "A thread: summarize runs lock.sh" comment is still true.
   - `docs/guide.md:334` "fails or is slow" is about the footer hook and is still true. No statement says the lock is read per log or that a read cannot time out.
8. Pass: no INVARIANTS.md regressions (see below).

## Invariants touched

- No owner answer is lost (`bot/**`): holds. The only bot change shares one lock read. A failed read still leaves the entry unrecorded, so the next sweep retries it. No answer or QUESTIONS.md path is touched.
- Merging stays gated (`scripts/**`): holds. No `gh` call is added.
- The rest (Rules agree across agents, State upgrades, Plugin paths): no paths touched. No REPO.md field, state format, or prompt changed.

## Spec checklist

- Key surfaces: none changed. The `drive-end.py` importable API gains an optional argument, as the ticket's Scope specifies.
- Out of scope: respected. `lock.sh`, `LOCK_READ_TIMEOUT`, the 120 s rule, `wait_for`, and the hook timeout are unchanged.
- No open questions to answer. `LOCK_TIMEOUT = 30` is an implementer-chosen value the ticket delegates.
- Naming: `LockReader` and `LOCK_TIMEOUT` state intent.
- Bot item: no Discord answer path is touched.
- gh item: no new call.

## Mutation record

`mutation-items.sh check <task checkout> origin/main ENG-244-implementer-4.md` exited 0 and printed nothing. There is no acceptance-test report of this ticket, so I passed no `--skip-hash` or `--skip-item`.

I checked the claim rows by reading. Each test name's claims have a row whose failing line checks that claim:
- hung test: error, not interrupted, lock call named, timeout named;
- LockReader tests: once for several logs; raised again for every log, never read as no locks;
- footer: once per project, stopped label;
- sweep tests: once per project and again next sweep, zero reads, read again after release, every log fails and nothing is posted.

The rejected alternatives (a module-level shared reader, a failure cached as an empty list, an unresolved path key) are each written as a working implementation.

## Bug regression record

- Hung test: fails at base on :243 (`(0, 'end: interrupted...') != (1, '')`), using a `sleep 3` variant because the base has no constant to lower.
- Footer test: fails at base on :518 (two reads for `down`).
- Sweep tests: the record says they fail at base, but partly because the base `summarize` rejects the forwarded `locks` argument. The ticket's Tests bullet requires the stub to forward it. The per-log count is isolated by the "summarize without `locks`" break (base sweep behaviour against the new script), which fails at :382. I accept this as the base-behaviour mutation. See notes.

## Lint

`commands.lint` passed at the tip: `bash -n`, `py_compile`, `shellcheck -S warning` (installed), `test_allow_coverage.py` (19 OK), `test_load_budget.py` (4 OK), and `migration-check.sh` (exit 0).

## Bot reconciliation

REPO.md has no `reviewBot` block, so I skipped this section.

## UI inspection

Not run: `commands.preview` is empty and the diff changes no browser UI.

## Non-blocking notes

- The hung-lock test leaves an orphan process. `tests/acceptance/test_drive_end.py:238`: the stub `sleep 30` runs as a child of the `bash lock.sh` process, which the timeout kills, so `sleep` lingers about 29 s after the test (and after the scratch dir is removed). It is harmless, but `exec sleep 30` in the stub would make the timeout kill reach it.
- The test helpers duplicate existing ones.
  - `test_drive_end.py:137` `load_module_at(path)` duplicates `load_module()` at :57. A `path=SCRIPT` parameter on `load_module` would avoid the second copy.
  - `test_drive_end_sweep.py:368` `LockReadTest.broken_flock` copies `DriveEndCase.broken_flock` (`test_drive_end.py:105`). They are in different files with no shared base; `fixture.py` would be the place for one copy.
- Some new or edited docstring lines are far wider than their neighbours (~100 columns): `bot/run.py:551` (128 columns), `scripts/drive-end.py:35` (118) and :41 (107). Rewrapping them would match the surrounding text.
- `drive_stopped`'s `locks(os.path.realpath(project))` only hits the cache because its key equals `end_of`'s `dirname(dirname(realpath(log)))`. If `reports/` were a symlink outside the project, the footer would read twice, as at base. That is not a regression, but nothing in the code states the coupling.
- In the bot, a stuck mutex now costs up to `LOCK_TIMEOUT` (30 s) per project per sweep inside the awaited `to_thread`, where before it hung for good. Bounding the whole `to_thread` call is out of scope per the ticket.
- The sweep tests' base failure is partly the forwarded-argument `TypeError` rather than the per-log read count. The ticket's prescribed stub makes that unavoidable at base, and the mutation record covers the count.

## Coverage

- Files reviewed in full diff: `scripts/drive-end.py`, `bot/run.py`, `tests/acceptance/test_drive_end.py`, `tests/acceptance/test_drive_end_sweep.py`. I also read `docs/guide.md:325-338` and `scripts/lock.sh` path resolution.
- Callers of `summarize`, `live_locks`, `end_of`, and `live_drive_lock` searched across `bot/`, `hooks/`, `scripts/`, `commands/`, and `agents/`: the only importer is `bot/run.py`, and the hook calls the `footer` CLI.
- REPO.md Review checklist: Every diff (no REPO.md, state, or prompt change), Scripts (usage header against exit codes: the timeout case is added to exit 1; no destructive step), and Bot (no interaction handler changed; no new background task). Engine prompts and Hook do not apply. No REVIEW.md exists.
- Not run, per the review rules: the acceptance tests.

## Verdict
verdict: APPROVE
tip: 20746cdb1ecdf8250fe44f8332e0cd2fa5aac65f
