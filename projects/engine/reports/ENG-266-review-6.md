# ENG-266 review (report 6)

- Ticket: ENG-266 (Feature, risk high). Branch `eng-266-drive-loop-plugin-updated`, tip
  `8b8b008e42ffd0722602a1e5308a54467461ff91`, base `origin/main` (`fc5887b`). Full review.
- Scratch: `worktrees/review-eng-266-drive-loop-plugin-updated` (removed after this report).
- Diff: `scripts/drive-loop.sh`, `scripts/drive-end.py`, `bot/run.py` (docstring), `docs/guide.md`,
  `tests/acceptance/test_drive_loop.py`, `tests/acceptance/test_drive_end.py`.

## Blocking findings

- scripts/drive-loop.sh:885-892 (with :286-295) - contract - A `plugin-updated` end whose `release`
  fails writes the drive request while its own stale lease still holds the manager lock (the branch's
  own test proves this: `test_drive_loop.py:2169` asserts `manager=held` when the request is written).
  The bot sweeps every 5 s (`bot/run.py` `REQUEST_CHECK`). `interactive_wait` sees a `drive`-kind holder,
  so it holds nothing back, takes the request, and starts `drive-loop.sh --from-answer`. The ticket says
  "The bot's restart then stops at the preflight, which pings the owner." That holds only while the
  script is still missing. When it is back by then, the preflight passes, the flock is free, and
  `lock_cmd acquire` returns `HELD drive ...` for the dead loop's owner. Lines 293-295 then print "a
  manager is already running ...; it routes the answer before it ends" and exit 0, with no log and no
  request. No live loop exists to route anything, the request is gone, and the old log is class `yield`
  with `notify: no`, so the drive stops without telling anyone. Two inputs reach this in production:
  - a `pull-main` of a `lock` port (delete `lock.sh`, add `lock.py`) whose iteration-top check and
    end-path `release` both fall inside the checkout's delete-then-write window. This is the case the
    test's "lands" row models (`test_drive_loop.py:2155`: "a port of lock finishing its pull").
  - any `plugin-updated` end whose `release` fails for another reason: `updated` waives the failure at
    `:888` for every missing name, not only `lock` and `plugin.py`.

  The ticket's contract does not cover the case where the script comes back before the lease lapses.
  It conflicts with itself here: criterion 5 accepts the lingering lease, and its restart claim assumes
  the script is still missing. Direction: the spec decides it (see Spec gaps).

## Acceptance criteria

1. pass - `test_a_script_missing_at_start_stops_the_loop_loudly` (`test_drive_loop.py:2085`). It has one
   row for each of the 10 names, with a scanner due. It checks exit 1, the single stderr line, no
   session, no flock file, no request, and classify gives `stop`/`yes` with the name in `reason`. Code
   at `drive-loop.sh:201-211` runs before `code-repo.sh` (:213), the usage-cap check, the flock, and
   `acquire`.
2. pass - `:2102` (7 literal names, removed in pass 1: exit 0, one pass, the updated line then only the
   total and `ended`) and `:2120` (all 11 names removed during the debounce, no session).
3. pass - `:2133` has sh, py, and neither rows for `lock` and each guard. The py rows fail under a
   `.sh`-only check (mutation rows at DL:172).
4. pass - The flock is free, the manager lock is free (held only for `plugin.py`), and
   `source=drive-loop` is set (`:2115-2118`). A `--lean` request, no downgrade of a full request, and a
   failed write exiting 1 hold by reading: the end calls the same `leave_request || exit 1` (`:892`)
   that `DeferredDriveTest` covers for a yield. No test runs those three clauses on this end (note 1).
5. pass, against the ticket as written - `:2154`. It checks exit 0, the request, a free flock, that the
   renewer is gone (`loop_pids`), and that another owner's acquire succeeds after the lease. The spec
   gap above is about what happens next.
6. pass - `test_drive_end.py`: one added row each in classify (`:164`), notify (`:354`, both `has_new`
   values), and footer (`:498`). `test_drive_loop.py:2112-2114` classifies a log the loop wrote.
7. pass - `:2176`. It checks that the phase, yield-requested, and release calls ran through the `.py`
   stub, and that the owner was still held after a pause longer than the lease (so the renew went
   through `.py`).
8. pass - `:2195` py rows run the stub with `[--lean] <project>`. The `.sh` restart is covered by
   `:2223` and the pre-existing rerun tests.
9. pass - `:2195` neither rows check exit 1, that the whole stderr is the one line, and a request
   (`lean=yes` for `--lean`).
10. pass - `:2223` starts from the plugin copy with `scripts/drive-loop.sh`. Two passes run, there is no
    `plugin-updated`, and the restart line is printed. Code: `plugin_root` is made absolute before the
    `cd`, and the restart path comes from `script_cmd`.
11. pass - `:2239` covers a swap between passes and a swap between discovery and pass 1. The
    unchanged `session_hooks` test pins the `.sh`-only value.
12. pass - The only pre-existing tests edited are setup changes (STUB step keys, `start` cwd/script,
    `plugin_copy` split) and three added table rows. No assertion changed.
13. pass - The header (:55-57, :80-101), the `drive-end.py` docstring, the `bot/run.py` docstring, and
    the `docs/guide.md` Stops/Messages bullets all state the plugin-updated end, no ping, and the
    restart from the request. The claims match the code, apart from the stale-lease case in the
    blocking finding.
14. pass for lint - `commands.lint` passes in full at the tip (bash -n, py_compile, shellcheck -S
    warning installed, allow coverage, load budget, migration-check). The full suite was not run
    (review runs no acceptance tests). The implementer records 97/97 modules passing.
15. See Invariants.

Mutation record: `mutation-items.sh check` over `origin/main` with `ENG-266-implementer-5.md` printed
nothing (exit 0; the hash is current). I read the claim rows and failing lines, and each cites an
assertion that checks its claim.

## Invariants touched

- Merging stays gated (scripts/**): holds. No gh call was added.
- No owner answer is lost (bot/**, docstring only): holds. Answers stay in QUESTIONS.md. The blocking
  finding loses a drive request and its restart, not an answer.
- Rules agree across agents: no prompt file is touched. A grep of agents/, commands/, pipelines/, and
  references/ found no statement of the loop's end classes that conflicts with the change.

## Bot reconciliation

REPO.md has no `reviewBot` block, so no bot ran.

## Non-blocking notes

1. Criterion 4's `--lean`, no-downgrade, and failed-write clauses have no test on the plugin-updated
   end. A `plugin-updated` row in `DeferredDriveTest.EXITS`/`end_at` would cover all three. This is
   left to acceptance-test.
2. The three `test_drive_end.py` rows have no `file:line` item rows in the mutation record, only prose
   (the DE:162 break). Each row does fail under that break, by reading.
3. `drive-loop.sh:381-385`: suppose a guard disappears between the iteration-top check and
   `session_settings`. The pass is recorded as `error`, and the retry sleeps `retry_wait` (60 s) before
   the check catches it. If the previous pass had also failed, the loop stops with
   `stopped: pass failed (error)` (notify yes) instead of `plugin-updated`. The window is narrow.
4. `plugin_missing` reports `plugin.py` "is missing" whenever the resolver fails for another reason
   (for example a syntax error in `plugin.py`). The comment says so, but the log text says "missing".
5. Line wrapping: `drive-loop.sh:59`, `bot/run.py:26` (about 170 columns), and `docs/guide.md:348-350`
   break lines unevenly, unlike the roughly 100-column wrap around them.
6. `PluginUpdateTest.kill_loops` kills by pid but does not assert the processes are gone (CLAUDE.md
   teardown rule). The test starts no background process itself, and the lease test asserts
   `loop_pids == []`.

## Coverage

- Read in full: the diff of all six files; `drive-loop.sh` at the tip (lines 1-913); `scripts/plugin.py`;
  `bot/run.py` request/interactive-wait paths; `drive-end.py` `owner_needed`; `lock.sh` lease header.
- UI inspection: not applicable (`commands.preview` empty; no browser UI).
- REPO.md Review checklist: Every diff (no REPO.md field change, no migration needed, no prompt
  path refs, rules-agree grep), Scripts (usage header vs parsing and exits, `cd`/repo tracing, no
  destructive step added), Bot (docstring only). Engine prompts: not touched.
- No LSP tool was available. Callers of `lock_sh`/`session_settings` were checked by grep, and no
  stale reference remains.

## Spec gaps

- What a plugin-updated end must do when its `release` failed (the stale drive lease outlives the
  loop) and the bot's restart from its request finds the missing script back before the lease
  lapses. Today the restart meets `HELD drive`, exits 0 as "a manager is already running", and drops
  the request with no ping (drive-loop.sh:286-295, 885-892). Candidate rules: (a) on that end, wait
  `CODE_FACTORY_LOCK_LEASE` seconds after stopping the renewer before writing the request; or (b) a
  `--from-answer` start that holds the loop flock and meets a `drive`-kind holder leaves a drive
  request instead of exiting as routed. The ticket stage decides, and the criterion 5 text (and
  `test_drive_loop.py:2169`'s `manager=held` at the write) follow. [mechanical]

## Verdict
verdict: NEEDS_SPEC
tip: 8b8b008e42ffd0722602a1e5308a54467461ff91
