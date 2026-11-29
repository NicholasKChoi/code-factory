# ENG-178 implementer report

- Ticket: ENG-178, "Resume the drive after an interactive manager releases the lock" (Bug, risk high)
- Branch: `eng-178-drive-resume-after-interactive` (local only, not pushed)
- Tip: `8183806f5d55c9dff3fd85db23ab020ccad472c8` (one commit on `origin/main` a15e37b)
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-178-drive-resume-after-interactive`

This run picked up an earlier implementer run that was cut off. It had left uncommitted edits in all
five files. `checkout.sh task` reused the checkout (`reused ... a15e37b`, with a warning about the
uncommitted changes). There was no `origin/<branch>`, so the pre-call record and own-commit check were
skipped as common.md allows. I checked each edit against the ticket and made three changes:
- narrowed one header sentence in `drive-loop.sh`;
- added the yield sentence to the Manager locks section of `docs/guide.md`, which Context's Docs line names;
- deleted one acceptance assertion that no break could fail (see Mutation checks).

Then I committed.

## Files touched

- `scripts/drive-loop.sh`: new `leave_request` (temp file in the state dir, then `mv -f` onto `drive-<key>.request`, with `source=drive-loop`). The loop calls it at three exits:
  - the held-interactive `--from-answer` exit, after `exec 9>&-`, with a new "deferred" stdout line;
  - both yield stops, through the end block, after the renewer is killed, the manager lock released, the EXIT trap cleared, and the flock dropped.
  The header comment is updated to match.
- `bot/run.py`: new `lock_sh` and `interactive_wait`. `take_request` leaves the request in place while a live interactive holder or a live yield request exists. A failed or unparsable read is logged and does not block. The module, `take_request`, and `request_loop` docstrings are updated.
- `bot/tests/test_discord.py`: three new `RequestLoopTest` cases and `lock`/`unblock`/`yield_path` helpers.
- `tests/acceptance/test_drive_loop.py`: new `DeferredDriveTest` (4 tests), an `mv` PATH shim that records the lock states when the request first appears, and a `start_from_answer` step in the claude stub.
- `docs/guide.md`: Answering questions from Discord (the drive-request paragraph and the `driveOnAnswer` yield sentence), plus the Manager locks yield sentence.

## Tests run

- `python3 -m unittest discover -s bot/tests` with discord.py 2.4.0 on PYTHONPATH: 116 run, all pass.
  - discord.py is not installed in the sandbox. I installed it with `uv pip install --target /tmp/claude-implementer-ENG-178/pylib`.
  - Without it (plain `commands.unit`): 116 run, OK, 39 skipped.
  - `RequestLoopTest` alone: 12 pass.
- Acceptance spec `tests/acceptance/test_drive_loop.py`, which I edited:
  - Command: `cd tests/acceptance && timeout 600 python3 -m unittest test_drive_loop`. 58 tests pass (162 s), run on the tree before the last two edits (a header comment and one assertion deletion).
  - After those edits, `python3 -m unittest test_drive_loop.DeferredDriveTest` on tip 8183806 in the mutate scratch: 4 pass.
  - `commands.acceptanceSetup` is empty. I did not run the whole acceptance suite.
- What the tests check:
  - The loop leaves the request at `bot/intake.py` `drive_request_path`, only after both locks are free. This is seen at the moment of the `mv`, not by polling.
  - A drive-loop holder leaves no request and keeps today's line.
  - A normal end leaves no request.
  - A repeat deferral replaces the request (one file).
  - The yield window loses no request.
  - The bot defers only on a live interactive holder or a live yield request, and starts once after release or lapse.
  - A failed read is logged and does not block.
  - The bot-to-loop chain is checked in two halves joined at the request path. Both test docstrings say so.

## Pre-existing tests edited

None. Existing `RequestLoopTest` cases stay hermetic without edits: `setUp` already sets `XDG_STATE_HOME` to a temp dir, which `lock.sh` reads, and that dir holds no lock and no yield file.

## Doc claims

- `bot/run.py` module docstring:
  - "for each drive request control.py or drive-loop.sh leaves". True by `control.py:write_request` and `drive-loop.sh:leave_request`.
  - "a request waits in place while an interactive manager holds the project's manager lock or waits for it". True by `run.py:take_request`, which returns before the read or remove when `interactive_wait` returns a reason.
- `bot/run.py` `LOCK_READ_TIMEOUT` comment: "lock.sh waits on a mutex other callers hold only briefly". True by `scripts/lock.sh:163-164` (`flock 8` on `manager.mutex`, check-then-write).
- `bot/run.py:lock_sh` docstring: "Runs lock.sh with args; returns its exit code, stdout, and stderr."
- `bot/run.py:interactive_wait` docstring: "Why the project's drive must wait: a live interactive manager holds its manager lock, or a live yield request says an interactive session waits for it; None when neither holds. A read that fails is logged and does not make it wait, since drive-loop.sh leaves the request again when it meets an interactive holder or yields." True by the code. The "leaves again" part is true by `drive-loop.sh` lines 165-168 and 673-674.
- `bot/run.py:take_request` docstring: "Unless an interactive manager holds or waits for the project's lock, removes the project's drive request, if any, then starts a drive for it unless covered."
- `bot/run.py:request_loop` docstring: "A request stays in place while an interactive manager holds or waits for the project's manager lock; once taken, it is removed before its drive starts, so it starts at most once and a failed start drops it."
- `scripts/drive-loop.sh` header:
  - "if an interactive manager holds the manager lock, leave a drive request (below) and exit 0." True by lines 164-169.
  - "The loop does not restart for a queued answer; it leaves a drive request instead." True by lines 673-674. There is no rerun `exec` when yielded.
  - "Drive request: the file control.py leaves (<state>/drive-<key>.request, here with source=drive-loop), replaced atomically, from which the question bot starts the loop again once no interactive manager holds or waits for the lock. The loop writes it only after it has released its flock and, at a yield stop, the manager lock, so no start after the write finds this loop's flock held." True by `leave_request` (mktemp then `mv -f`), its call sites after `exec 9>&-`, and `run.py:take_request`.
- `scripts/drive-loop.sh` end-block comment: "Drop both locks first, then check (or, after a yield, leave the drive request), so a later start runs its own loop instead of queueing on this one." True by lines 669-674.
- `docs/guide.md`:
  - "While an interactive manager holds the project, or waits for its lock, the bot leaves the request in place and starts the drive once that manager releases the lock (or its lease lapses)." True by `run.py:interactive_wait`. `lock.sh status` omits lapsed leases, shown by the "lease lapses" row.
  - "It then releases its locks and leaves a drive request, so the drive, with any answer queued meanwhile, resumes once that session releases the lock. An answer that starts a loop while an interactive manager holds the project leaves a drive request the same way." True by `drive-loop.sh` lines 164-169 and 665-674, and `run.py:take_request`.
  - "The stopped drive leaves a drive request, from which the question bot starts it again once the lock is released." True by the same lines.

## Pinned outputs

None. The interactive line pinned is the one the script prints: "an interactive manager holds test; the drive is deferred until it releases the lock: interactive manager (owner bob), mode retro". It is followed by lock.sh's phase and updated suffix, which the test does not pin.

## Bug regression at base

- Base: `origin/main` a15e37b4c77ebbe2f33e98f2541e98126a225aa7, scratch `regress-ENG-178`. Both new test files were copied in.
- `cd tests/acceptance && timeout 300 python3 -m unittest test_drive_loop.DeferredDriveTest`: FAILED (failures=5).
  - `test_a_held_manager_lock_under_from_answer [interactive holder]` failed at test_drive_loop.py:580 (`line.startswith(says)`). The output was "a manager is already running for test; it routes the answer before it ends: interactive manager (owner bob)..." and no request was left.
  - `test_a_yield_stop... [yield before pass 1]` and `[yield before pass 2]` failed at :612 (request exists: False != True).
  - `test_a_start_during_a_yielding_pass_loses_no_request` failed at :625 ("the sweep ran": no request was ever written).
  - `test_a_second_deferral_replaces_the_request` failed at :594 (0 != 2).
- `cd bot/tests && PYTHONPATH=<pylib> timeout 120 python3 -m unittest discover -s . -p test_discord.py -k RequestLoopTest`: FAILED (failures=5, errors=4).
  - `test_a_request_waits... [interactive holder that releases | lease lapses | yield request with the lock free | yield request with a drive-loop holder]` failed at test_discord.py:814: a drive started while held.
  - `test_the_drive_resumes_once_the_interactive_holder_releases` failed at :859 (two starts while the holder was live).
  - The failed-read test errors at :837 because `run.LOCK` does not exist at the base.

## Mutation checks

- The checks ran in scratch `mutate-ENG-178`, a clone of the branch at 8183806. The task tree was clean, so there was nothing to copy.
- Provisioning: the repo has no lockfile install. discord.py 2.4.0 came from `/tmp/claude-implementer-ENG-178/pylib` through PYTHONPATH. That is a scratch-dir install, not the task checkout's dependencies. `commands.codegen` and `commands.acceptanceSetup` are empty.
- Driver: `/tmp/claude-implementer-ENG-178/mut.py` with `muts.py`. Each break is applied, one test is run, then `git checkout -- <file>` and `git diff --exit-code`. All reported `clean=True`.
- Unbroken baseline in the scratch: RequestLoopTest 12 pass; DeferredDriveTest 4 pass.
- `tree-record.sh` on the task checkout before: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` (empty status listing). After: see the end of this section.

Line numbers are tip 8183806. "run" is `bot/run.py`, "dl" is `scripts/drive-loop.sh`, "lock" is `scripts/lock.sh`. Failing lines are in `bot/tests/test_discord.py` (td) or `tests/acceptance/test_drive_loop.py` (ta).

| Item | Break | Failed at |
|---|---|---|
| td:773 assertion (lock helper rc) | lock:253 `release` exits 1 | td:773 (via :816), row "interactive holder that releases" |
| td:793 test (claim: waits while held or waited for) | run:176 interactive treated as not blocking (`== "nope"`) | td:814 rows 1, 2 |
| td:802 row "interactive holder that releases" | lock:253 release exits 1 | td:773 in that row only |
| td:802 row "interactive holder whose lease lapses" | run:170 reads the manager-<key>.json record directly, ignoring the lease (alternative: file presence, not lease) | td:818 in that row only |
| td:802 row "yield request with the lock free" | run:184 yield request ignored (`if False`) | td:814 (rows 3, 4) |
| td:802 row "yield request with a drive-loop holder" | run:181 yield checked only when no holder (`if locks: return None`) | td:814 in that row only |
| td:802 row "drive-loop holder without a yield request" | run:176 any holder blocks (`if locks:`) (alternative: any holder, not interactive) | td:818 (rows 4, 5) |
| td:811 assertion assertNoLogs | run:186 `if True:` warns on every non-live yield read | td:811 all rows |
| td:814 assertion starts == [] | run:176 interactive not blocking | td:814 |
| td:815 assertion request still present | run:200 lock checked after the request is removed (alternative: check after remove) | td:815 rows 1-4 |
| td:818 assertion started once | run:176 any holder blocks | td:818 row 5 |
| td:819 assertion request removed | run:207 taken request remembered by content instead of removed (alternative: dedupe, not remove) | td:819 all rows |
| td:821 test (claim: failed read does not hold back) | run:179 status failure drops the request and returns | td:840 rows 1-3 |
| td:829 row "status exits 1" | run:171 nonzero status logs and blocks | td:840 that row only |
| td:829 row "status prints a line that is not JSON" | run:173 JSON error logs and blocks | td:840 that row only |
| td:829 row "status prints JSON that is not a lock record" | run:174 record type check removed (`if False`) | td:840 that row only |
| td:829 row "yield-requested exits 2" | run:188 non-0/3 exit logs and blocks | td:840 that row only |
| td:837 assertion assertLogs | run:179 status warning removed (`pass`) | td:837 rows 1-3 |
| td:840 assertion started once | run:179 status failure drops the request without a start | td:840 rows 1-3 |
| td:841 assertion request removed | run:207 content dedupe instead of remove | td:841 all rows |
| td:843 test (claim: resumes once the holder releases) | run:210 requests with source=drive-loop ignored | td:864 |
| td:859 assertion one start while held | run:176 interactive not blocking | td:859 |
| td:860 assertion request still present | run:200 lock checked after remove | td:860 |
| td:864 assertion second start after release | run:210 drive-loop-sourced requests ignored | td:864 |
| td:865 assertion request removed | run:207 content dedupe instead of remove | td:865 |
| ta:561 assertion (hold helper) | lock:240 prints `ACQUIRED!` | ta:561 both rows |
| ta:563 test (claim: held manager lock under --from-answer); base reproduction | dl:164-169 interactive branch deleted (the base) | ta:580 interactive row |
| ta:573 row "interactive holder" | dl:166 `leave_request` removed | ta:582 that row |
| ta:573 row "drive-loop holder" | dl:171 `leave_request` added in the non-interactive branch (alternative: any holder defers) | ta:582 that row |
| ta:577 assertion rc 0 | dl:168 `exit 1` | ta:577 |
| ta:578 assertion no claude session | dl:165 a `"$claude" -p` session started in the branch | ta:578 |
| ta:580 assertion line start | dl:164-169 branch deleted | ta:580 |
| ta:581 assertion no "routes the answer" | dl:167 line gains "; it routes the answer" | ta:581 |
| ta:582 assertion request exists | dl:166 `leave_request` removed | ta:582 |
| ta:583 assertion locks at write | dl:165-166 `leave_request` moved before `exec 9>&-` (alternative: write before releasing the flock) | ta:583 |
| ta:586 assertion content | dl:139 `source=bot` | ta:586 |
| ta:588 test (claim: second deferral replaces) | dl:140 `mv -fb` (keeps a backup) | ta:595 |
| ta:593 assertion rc 0 | dl:137 no-clobber (`[[ -e request ]] && return 1`) | ta:593 |
| ta:594 assertion two writes | dl:137 an existing request kept (`&& return 0`) (alternative: keep, not replace) | ta:594 |
| ta:595 assertion one file | dl:140 `mv -fb` | ta:595 |
| ta:597 test (claim: request after releasing locks) | dl:669-674 request written before the renewer kill and release (alternative: write first) | ta:613 rows 1, 2 |
| ta:604 row "yield before pass 1" | dl:519 `yielded=0` | ta:612 that row only |
| ta:604 row "yield before pass 2" | dl:529 `yielded=0` | ta:612 that row only |
| ta:604 row "normal end without a yield" | dl:673 `if true` (request on every clean end) | ta:612 that row only |
| ta:610 assertion rc 0 | dl:674 `status=1` after a yield | ta:610 rows 1, 2 |
| ta:611 assertion passes run | dl:526 in-loop yield check `if false` | ta:611 row 2 |
| ta:612 assertion request exists | dl:674 `leave_request` replaced by `:` (the base) | ta:612 rows 1, 2 |
| ta:613 assertion locks at write | dl:669-674 write moved before release; also a write between `trap - EXIT` and `exec 9>&-` (flock still held) | ta:613 rows 1, 2 (both breaks) |
| ta:615 test (claim: loses no request) | dl:669-674 write moved before release | ta:626 |
| ta:621 assertion rc 0 | dl:674 `status=1` after a yield | ta:621 |
| ta:623 assertion nested start queued | dl:152 `exit 1` on a flock-held --from-answer | ta:623 |
| ta:625 assertion the sweep ran | dl:674 `leave_request` replaced by `:` (the base) | ta:625 |
| ta:626 assertion request present | dl:669-674 write moved before release (the yield-window race) | ta:626 |

I deleted one assertion: `assertFalse(os.path.exists(<counter>))` after `calls(s) == []`. The stub writes `calls.jsonl` before `counter` in every session, so no break can fail the second without the first. `calls(s) == []` now carries the "no claude session ran" message.

The first attempt at the "write before release" break for ta:615 duplicated the write instead of moving it, and passed. That was correctly not a realistic alternative. The moved version (above) fails at ta:626.

tree-record after, run once both scratches were removed: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` with an empty status listing. It matches the before record. Both `mutate-ENG-178` and `regress-ENG-178` were removed.

## Codegen, build, lint

- codegen and build: not set in REPO.md.
- lint (`commands.lint`, shellcheck present): passed. That run came before the last test-file assertion deletion. The edited test file ran under unittest afterwards, so it compiles.
- No stage was skipped. I did not run the full acceptance suite (acceptance-test owns it).

## Invariant check

- No owner answer is lost (`bot/**`): upheld and strengthened. A request is never removed while it would be spent at the lock. A failed read falls back to today's take-and-start.
- Rules agree across agents: no `agents/`, `commands/`, `pipelines/`, or `references/` prompt states the dropped-answer behavior. `commands/manage.md`'s yield sentence is still true. `commands/drive.md` and `commands/file.md` needed no edit.
- Merging stays gated: no PR step was added.
- Plugin paths stay portable: no `commands/` edit.
- State upgrades: no new state file format. The request file already exists, and its format (`at=`, `source=`) is unchanged. No migration.

## Unverified assumptions added

None. Every lock and yield interaction in the tests runs against the real `lock.sh`. The only stubs are `start_drive` in the chain case and a `lock.sh` stub for the failure rows.

## Out-of-scope findings

- `bot/tests/test_discord.py` `RequestLoopTest` cannot be selected by its dotted name. `python3 -m unittest test_discord.RequestLoopTest.<method>` raises `TypeError: missing 1 required positional argument: 'self'`, because `__init__` rebinds the coroutine tests through `quiescent`. `-k <method>` works.
- Neither `pip` nor discord.py is in the sandbox; `uv pip install --target` works as a stand-in. REPO.md Tooling gaps could name it.

## Verdict
verdict: needs_review
tip: 8183806f5d55c9dff3fd85db23ab020ccad472c8
