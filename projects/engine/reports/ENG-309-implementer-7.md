# ENG-309 implementer report 7 (Rework 1)

- Ticket: ENG-309, Port drive-loop.sh to drive-loop.py. This pass fixes the one item in Rework 1.
- Branch: `eng-309-port-drive-loop`
- Tip: `c0d43d91628ba961bcafa86ff45d2a005f34e32f` (one commit on top of the bounced tip 4fe5e1c7)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-309-port-drive-loop
- Own-commit check: skipped. The checkout had no `origin/eng-309-port-drive-loop` ref before the call. `checkout.py task` reported `reused ... 4fe5e1c7`, so the tip did not move.

## Rework 1 fixes applied

- [x] scripts/drive-loop.py:480: I applied the fix verbatim. `_DATE`'s year separator changed from `(?:\s*,\s*|\s+)` to `(?:\s*,\s+|\s+,?\s*)`. I added the row `("month-day year with no space after the comma", "%s,%d %s" % (day, today.tm_year, twelve(ahead)), False)` to `reset_rows` (tests/acceptance/test_drive_loop_port.py:183).
  - Before the fix (break `old-separator`), the row fails at :226: `5486 not less than or equal to 3.9 : the hour fallback`. The port parsed the date, and the shell waited the fallback.
  - After the fix the row passes, so both impls wait the fallback.
  - The check at :226 is the same one the review cited as :225. It moved down one line because of the new row.

## Files touched

- scripts/drive-loop.py: the `_DATE` year separator, one line.
- tests/acceptance/test_drive_loop_port.py: one new `reset_rows` row.
- tickets/ENG-309-port-drive-loop.md (state dir): ticked the Rework 1 box.

## Tests run

All passed:

| Run | Result |
|---|---|
| `test_drive_loop_port` | 10 tests OK, in the task checkout and in the scratch before the breaks |
| `test-parallel.py -j 8 test_drive_loop_port test_drive_loop_model test_drive_loop` | 3/3 modules passed |
| `commands.unit` | 163 tests OK, 66 skipped (discord.py is missing; REPO.md Tooling gaps) |

Invariants these tests encode:
- For each reset text, the port waits what the archived `.sh` waits.
- A comma with no whitespace after it is rejected, as GNU `date -d` rejects it.

Acceptance spec file I edited: `tests/acceptance/test_drive_loop_port.py`.
- Single-file commands: `python3 -m unittest discover -s tests/acceptance -p test_drive_loop_port.py -k LimitResetTest` (OK, 1 test), then the whole module through `test-parallel.py` as above.
- `commands.acceptanceSetup` is empty.
- I did not run the whole acceptance suite. That run belongs to acceptance-test.

## Pre-existing tests edited

None. The only test edit is the new row in this branch's own `test_drive_loop_port.py`.

## Doc claims

No doc or comment sentence was added or changed. The comment at drive-loop.py:472 ("a subset of the forms GNU `date -d` reads") is now true: the forms the review found the port parsing but `date -d` rejecting (`Dec 21,2026`, `Dec21,2026`, and the same with a time) now fail `_DATE`.

## Pinned outputs

None.

## Mutation checks

`mutation-items.py` run the table was built from:

`at c0d43d91628ba961bcafa86ff45d2a005f34e32f 4abaf6b2f32a85bd`

The new row shifts every item from `test_drive_loop_port.py:183` on by one line, so every item from :207 on was broken again at c0d43d91. The items before :183 have the same lines and text as in report 5, and their rows below carry over from report 5. Their breaks touch code this pass did not change.

How the breaks ran:
- They ran in the `mutate-ENG-309` scratch, made with `checkout.py scratch "$PROJECT_DIR" mutate-ENG-309 eng-309-port-drive-loop eng-309-port-drive-loop` at c0d43d91. The task checkout was clean and committed, so nothing needed copying in.
- No provisioning was needed: the code is stdlib only. The baseline `test_drive_loop_port` passed in the scratch (10 tests OK).
- A driver outside the checkouts (/tmp/implementer-ENG-309/breaks.py) applied each break as an exact one-occurrence text replacement in `scripts/drive-loop.py`. It ran `py_compile`, then the named test with `python3 -m unittest` in `tests/acceptance` under `timeout`, then reset with `git checkout -- scripts/drive-loop.py` and `git diff --exit-code`.
- The scratch was removed with `checkout.py remove`.

`tree-record.py` on the task checkout:
- Before: status listing empty; `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
- After: status listing empty; `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
- The two match.

Path shorthand in the table: `D` = `scripts/drive-loop.py`, `E` = `scripts/drive-end.py`, `C` = `scripts/control.py`.

| item | break | alternative substituted | failing assertion |
|---|---|---|---|
| tests/acceptance/test_control.py:278 | C:126 loop command `.replace("drive-loop.py", "drive-loop.sh")` | | tests/acceptance/test_control.py:278 |
| tests/acceptance/test_control.py:284 | C:139 text "with drive-loop.py from" changed to "with drive-loop.sh from" | | tests/acceptance/test_control.py:284 |
| tests/acceptance/test_control.py:445 | C:126 loop command `.replace("drive-loop.py", "drive-loop.sh")` | | tests/acceptance/test_control.py:445 |
| tests/acceptance/test_drive_end.py:195 | E:73 `NOT_RUN` accepts `next\.(?:sh)` only | | tests/acceptance/test_drive_end.py:213 |
| claim tests/acceptance/test_drive_end.py:195 "a log names callees in either spelling" | E:73 `NOT_RUN` accepts `.sh` only | | tests/acceptance/test_drive_end.py:213 |
| claim tests/acceptance/test_drive_end.py:195 "with one outcome" | E:72 `STOP` gets `(?!.*\.py)`, so a `.py` stop line gets a different class | | tests/acceptance/test_drive_end.py:213 |
| tests/acceptance/test_drive_end.py:209 | [plugin update] E:70 `plugin-updated:` changed to `plugin-updatedX:`; [wait pick], [drained pick] E:73 `.sh` only; [proxy stop], [forced-pick stop] E:72 `(?!.*\.py)`; [discovery issue] E:74 `PASS` changed to `passX` | | tests/acceptance/test_drive_end.py:212 (plugin update, discovery issue); tests/acceptance/test_drive_end.py:213 (wait, drained, proxy, forced-pick) |
| tests/acceptance/test_drive_end.py:212 | E:70 `plugin-updated:` changed to `plugin-updatedX:` | | tests/acceptance/test_drive_end.py:212 |
| tests/acceptance/test_drive_end.py:213 | E:73 `NOT_RUN` accepts `.sh` only | | tests/acceptance/test_drive_end.py:213 |
| tests/acceptance/test_drive_loop.py:547 | D:704 request-write message prints `"drive-loop.sh"` instead of `NAME` | | tests/acceptance/test_drive_loop.py:547 |
| tests/acceptance/test_drive_loop.py:2032 | D:704 the same | | tests/acceptance/test_drive_loop.py:2032 |
| tests/acceptance/test_drive_loop_port.py:104 | scripts/plugin.py:45 returns `["python3", py]` instead of `sys.executable` | | tests/acceptance/test_drive_loop_port.py:108 |
| claim tests/acceptance/test_drive_loop_port.py:104 "resolves to its py" | scripts/plugin.py:45 returns `"python3"` | | tests/acceptance/test_drive_loop_port.py:108 |
| claim tests/acceptance/test_drive_loop_port.py:104 "no shell script is left" | restore `scripts/drive-loop.sh` from origin/main | | tests/acceptance/test_drive_loop_port.py:109 |
| tests/acceptance/test_drive_loop_port.py:108 | scripts/plugin.py:45 returns `"python3"` | | tests/acceptance/test_drive_loop_port.py:108 |
| tests/acceptance/test_drive_loop_port.py:109 | restore `scripts/drive-loop.sh` from origin/main | | tests/acceptance/test_drive_loop_port.py:109 |
| tests/acceptance/test_drive_loop_port.py:115 | D:804 `fcntl.flock` changed to `fcntl.lockf` | lockf (POSIX record lock) instead of flock | tests/acceptance/test_drive_loop_port.py:128 (py holds rows); tests/acceptance/test_drive_loop_port.py:131 (sh holds rows) |
| claim tests/acceptance/test_drive_loop_port.py:115 "each form" | D:804 `fcntl.lockf`: both directions fail | lockf instead of flock | tests/acceptance/test_drive_loop_port.py:128 (py holds); tests/acceptance/test_drive_loop_port.py:131 (sh holds) |
| claim tests/acceptance/test_drive_loop_port.py:115 "refuses" | D:810 refusal message changed to "loop running for %s" | | tests/acceptance/test_drive_loop_port.py:131 |
| claim tests/acceptance/test_drive_loop_port.py:115 "while the other holds the flock" | D:804 `fcntl.lockf` | lockf instead of flock | tests/acceptance/test_drive_loop_port.py:131 |
| tests/acceptance/test_drive_loop_port.py:122 | [sh holds, ()] D:810 message changed; [sh holds, --from-answer] D:807 `touch(self.rerun)` dropped; [py holds, ()] and [py holds, --from-answer] D:804 flock replaced by `pass` | | tests/acceptance/test_drive_loop_port.py:131; tests/acceptance/test_drive_loop_port.py:132; tests/acceptance/test_drive_loop_port.py:128 |
| tests/acceptance/test_drive_loop_port.py:128 | D:804 flock replaced by `pass` | | tests/acceptance/test_drive_loop_port.py:128 |
| tests/acceptance/test_drive_loop_port.py:131 | D:810 message changed to "loop running for %s" | | tests/acceptance/test_drive_loop_port.py:131 |
| tests/acceptance/test_drive_loop_port.py:132 | D:807 `touch(self.rerun)` dropped | | tests/acceptance/test_drive_loop_port.py:132 |
| tests/acceptance/test_drive_loop_port.py:133 | D:810 the refused loop first runs one stub session (`child([self.claude, "-p", "x"])`) | | tests/acceptance/test_drive_loop_port.py:133 |
| tests/acceptance/test_drive_loop_port.py:135 | D:1261 before closing, `end()` starts `/bin/sleep 8` with `pass_fds=(flock_fd,)` | | tests/acceptance/test_drive_loop_port.py:135 |
| tests/acceptance/test_drive_loop_port.py:146 | D:804 flock replaced by `pass` | | tests/acceptance/test_drive_loop_port.py:146 |
| tests/acceptance/test_drive_loop_port.py:147 | D:832 lock `release` right after acquire | | tests/acceptance/test_drive_loop_port.py:147 |
| tests/acceptance/test_drive_loop_port.py:152 | D:834 the handler loop installs SIGTERM only | | tests/acceptance/test_drive_loop_port.py:157 |
| claim tests/acceptance/test_drive_loop_port.py:152 "each signal" | [SIGTERM] D:834 SIGHUP only; [SIGHUP] D:834 SIGTERM only; [SIGINT] D:191 `if False:` makes SIGINT fatal at once | SIGINT fatal at once instead of bash's deferral | tests/acceptance/test_drive_loop_port.py:157 (TERM, HUP); tests/acceptance/test_drive_loop_port.py:158 (INT) |
| claim tests/acceptance/test_drive_loop_port.py:152 "during a session" | D:832 release right after acquire, so no lock is held during the session | | tests/acceptance/test_drive_loop_port.py:147 |
| tests/acceptance/test_drive_loop_port.py:154 | [SIGTERM] D:834 SIGHUP only; [SIGHUP] D:834 SIGTERM only; [SIGINT] D:191 `if False:` | | tests/acceptance/test_drive_loop_port.py:157; tests/acceptance/test_drive_loop_port.py:157; tests/acceptance/test_drive_loop_port.py:158 |
| tests/acceptance/test_drive_loop_port.py:157 | D:834 SIGTERM only (a HUP leaves the manager lock held) | | tests/acceptance/test_drive_loop_port.py:157 |
| tests/acceptance/test_drive_loop_port.py:158 | D:191 `if False:`: SIGINT fatal at once, rc -2 against the shell's 0, locks free | | tests/acceptance/test_drive_loop_port.py:158 |
| tests/acceptance/test_drive_loop_port.py:207 | D:1122 the limit branch's `return "redo"` replaced by `raise Stop(3)` | | tests/acceptance/test_drive_loop_port.py:207 |
| tests/acceptance/test_drive_loop_port.py:208 | D:1122 the limit branch's `return "redo"` changed to `return "continue"` (the limit pass counts toward the cap) | | tests/acceptance/test_drive_loop_port.py:208 |
| tests/acceptance/test_drive_loop_port.py:211 | D:1118 note changed to "pass %d hit the limit; paused until %s" | | tests/acceptance/test_drive_loop_port.py:211 |
| tests/acceptance/test_drive_loop_port.py:216 | D:488 `parse_reset` returns None at once | | tests/acceptance/test_drive_loop_port.py:224 |
| claim tests/acceptance/test_drive_loop_port.py:216 "reset text waits" | D:488 `parse_reset` returns None at once | | tests/acceptance/test_drive_loop_port.py:224 |
| tests/acceptance/test_drive_loop_port.py:218 | [12-hour time] D:513 meridian `startswith("a")`; [time with minutes] D:509 minute set to 0; [month-day without a comma] D:502 day + 1; [month-day with a comma] D:483 first form gets `,?` after the date; [month-day year with no space after the comma] D:480 old separator `(?:\s*,\s*\|\s+)`; [parenthesized zone] D:529 the `resets` regex keeps `(`; [unparseable text] D:495 a no-match returns now + 600; [past today] D:536 rollover `t += 86400` dropped | comma forms accepted (the month-day comma row, and the old separator for the no-space row) | tests/acceptance/test_drive_loop_port.py:229; tests/acceptance/test_drive_loop_port.py:229; tests/acceptance/test_drive_loop_port.py:229; tests/acceptance/test_drive_loop_port.py:226; tests/acceptance/test_drive_loop_port.py:226; tests/acceptance/test_drive_loop_port.py:224; tests/acceptance/test_drive_loop_port.py:226; tests/acceptance/test_drive_loop_port.py:228 |
| tests/acceptance/test_drive_loop_port.py:224 | D:488 `parse_reset` returns None at once | | tests/acceptance/test_drive_loop_port.py:224 |
| tests/acceptance/test_drive_loop_port.py:226 | D:534 fallback `now + 7200` | | tests/acceptance/test_drive_loop_port.py:226 |
| tests/acceptance/test_drive_loop_port.py:228 | D:536 `t += 86400` rollover dropped | | tests/acceptance/test_drive_loop_port.py:228 |
| tests/acceptance/test_drive_loop_port.py:229 | D:509 minute set to 0 | | tests/acceptance/test_drive_loop_port.py:229 |
| tests/acceptance/test_drive_loop_port.py:240 | D:1245 `raise Stop(self.status or 3)` | | tests/acceptance/test_drive_loop_port.py:240 |
| tests/acceptance/test_drive_loop_port.py:248 | D:901 `*self.mcp_args` dropped from the pass session's claude argv | | tests/acceptance/test_drive_loop_port.py:259 |
| claim tests/acceptance/test_drive_loop_port.py:248 "both forms pass the same session flags" | D:901 `*self.mcp_args` dropped | | tests/acceptance/test_drive_loop_port.py:259 |
| tests/acceptance/test_drive_loop_port.py:254 | [installed with a foreign plugin] D:849 foreign plugins mapped to True; [plugin dir, no other plugin] D:854 `--plugin-dir` dropped | | tests/acceptance/test_drive_loop_port.py:259; tests/acceptance/test_drive_loop_port.py:259 |
| tests/acceptance/test_drive_loop_port.py:257 | D:162 `guards` order reversed | | tests/acceptance/test_drive_loop_port.py:257 |
| tests/acceptance/test_drive_loop_port.py:259 | D:901 `*self.mcp_args` dropped | | tests/acceptance/test_drive_loop_port.py:259 |
| tests/acceptance/test_drive_loop_port.py:284 | D:566 the renewer returns after its first renew | | tests/acceptance/test_drive_loop_port.py:298 |
| claim tests/acceptance/test_drive_loop_port.py:284 "renews" | D:566 one renew, then the thread returns | | tests/acceptance/test_drive_loop_port.py:298 |
| claim tests/acceptance/test_drive_loop_port.py:284 "reach a lock replaced mid run" | D:553 and D:566: the Renewer copies the scripts dir at start and renews through that pinned `lock.py` | lock pinned at start instead of resolved per call | tests/acceptance/test_drive_loop_port.py:298 |
| tests/acceptance/test_drive_loop_port.py:292 | D:1245 `raise Stop(self.status or 3)` | | tests/acceptance/test_drive_loop_port.py:292 |
| tests/acceptance/test_drive_loop_port.py:294 | D:814 owner prefix `loop-` | | tests/acceptance/test_drive_loop_port.py:294 |
| tests/acceptance/test_drive_loop_port.py:298 | D:566 return after the first renew | | tests/acceptance/test_drive_loop_port.py:298 |
| tests/acceptance/test_drive_loop_port.py:299 | D:566 renew with owner `"x"` | | tests/acceptance/test_drive_loop_port.py:299 |
| tests/acceptance/test_drive_loop_port.py:301 | D:165 `RENEW_EVERY = 19` | | tests/acceptance/test_drive_loop_port.py:301 |
| tests/acceptance/test_drive_loop_port.py:302 | D:1251 `end()` forks a child that closes stdio and lingers 8 s | | tests/acceptance/test_drive_loop_port.py:302 |
| tests/acceptance/test_drive_loop_port.py:303 | D:1262 `/bin/sleep 8` started with `pass_fds=(self.flock_fd,)` before `close_flock()` | | tests/acceptance/test_drive_loop_port.py:303 |
| tests/acceptance/test_drive_loop_port.py:304 | D:1252 the release in `end()` replaced by `release_rc = 0` | | tests/acceptance/test_drive_loop_port.py:304 |
| tests/acceptance/test_drive_loop_port.py:310 | D:804 and D:227: the flock fd is set inheritable, and Popen gets `close_fds=False` | children inherit the descriptor | tests/acceptance/test_drive_loop_port.py:316 |
| claim tests/acceptance/test_drive_loop_port.py:310 "sessions hold no lock descriptor" | D:991 and D:227: the discovery fd is set inheritable, and Popen gets `close_fds=False` | | tests/acceptance/test_drive_loop_port.py:316 |
| tests/acceptance/test_drive_loop_port.py:313 | D:1245 `raise Stop(self.status or 3)` | | tests/acceptance/test_drive_loop_port.py:313 |
| tests/acceptance/test_drive_loop_port.py:315 | D:1236 `if self.passes:` changed to `if False:` (no pass after discovery) | | tests/acceptance/test_drive_loop_port.py:315 |
| tests/acceptance/test_drive_loop_port.py:316 | D:804 and D:227: the flock fd is inheritable, `close_fds=False` | | tests/acceptance/test_drive_loop_port.py:316 |
| tests/acceptance/test_drive_loop_port.py:317 | D:1252 `release_rc = 0` (no release) | | tests/acceptance/test_drive_loop_port.py:317 |
| tests/acceptance/test_drive_loop_port.py:341 | D:1251 and D:1266: the rerun check and `execvp` moved before the manager-lock release, and the after-release branch made `elif False:` | exec before release | tests/acceptance/test_drive_loop_port.py:362 |
| claim tests/acceptance/test_drive_loop_port.py:341 "restart" | D:1251 and D:1266: exec before release | exec before release | tests/acceptance/test_drive_loop_port.py:362 |
| tests/acceptance/test_drive_loop_port.py:344 | [(), queued] D:1274 `if not restart:` changed to `if True:`; [--lean, queued] D:1270 `--lean` dropped; [(), not queued] D:1266 `elif True:` | | tests/acceptance/test_drive_loop_port.py:357; tests/acceptance/test_drive_loop_port.py:364; tests/acceptance/test_drive_loop_port.py:360 |
| tests/acceptance/test_drive_loop_port.py:357 | D:1274 `if True:`: "cannot start again", rc 1 | | tests/acceptance/test_drive_loop_port.py:357 |
| tests/acceptance/test_drive_loop_port.py:358 | D:1280 one stub session runs before the exec | | tests/acceptance/test_drive_loop_port.py:358 |
| tests/acceptance/test_drive_loop_port.py:360 | D:1266 `elif True:` (a restart without a marker) | | tests/acceptance/test_drive_loop_port.py:360 |
| tests/acceptance/test_drive_loop_port.py:362 | D:1282 `os.execvp(restart[0], restart)` replaced by `pass` | | tests/acceptance/test_drive_loop_port.py:362 |
| tests/acceptance/test_drive_loop_port.py:364 | D:1270 `--lean` dropped from the restart argv | | tests/acceptance/test_drive_loop_port.py:364 |
| tests/acceptance/test_drive_loop_port.py:369 | D:655 `suffix > 999` (the loop runs on with a `_100` log) | | tests/acceptance/test_drive_loop_port.py:377 |
| claim tests/acceptance/test_drive_loop_port.py:369 "no free log name" | D:655 `suffix > 999` | | tests/acceptance/test_drive_loop_port.py:377 |
| claim tests/acceptance/test_drive_loop_port.py:369 "names the loop" | D:656 the message prints `"drive-loop"` instead of `NAME` | | tests/acceptance/test_drive_loop_port.py:379 |
| tests/acceptance/test_drive_loop_port.py:377 | D:655 `suffix > 999` | | tests/acceptance/test_drive_loop_port.py:377 |
| tests/acceptance/test_drive_loop_port.py:378 | D:658 `raise Stop(2)` | | tests/acceptance/test_drive_loop_port.py:378 |
| tests/acceptance/test_drive_loop_port.py:379 | D:656 `"drive-loop"` instead of `NAME` | | tests/acceptance/test_drive_loop_port.py:379 |
| tests/acceptance/test_drive_loop_port.py:381 | D:719 `release_on_exit` skips the release | | tests/acceptance/test_drive_loop_port.py:381 |
| tests/acceptance/test_drive_loop_port.py:395 | D:253 `hm()` first runs `subprocess.run(["date"])` | | tests/acceptance/test_drive_loop_port.py:420 |
| claim tests/acceptance/test_drive_loop_port.py:395 "a full run" | D:1122 the limit pass's `return "continue"` (pass numbering shifts) | | tests/acceptance/test_drive_loop_port.py:426 |
| claim tests/acceptance/test_drive_loop_port.py:395 "without them" | D:253 `hm()` runs `date` | | tests/acceptance/test_drive_loop_port.py:420 |
| tests/acceptance/test_drive_loop_port.py:420 | D:253 `hm()` runs `date` | | tests/acceptance/test_drive_loop_port.py:420 |
| tests/acceptance/test_drive_loop_port.py:421 | D:1245 `raise Stop(self.status or 3)` | | tests/acceptance/test_drive_loop_port.py:421 |
| tests/acceptance/test_drive_loop_port.py:424 | D:1118 note changed to "pass %d hit the limit; paused until %s" | | tests/acceptance/test_drive_loop_port.py:424 |
| tests/acceptance/test_drive_loop_port.py:426 | D:1122 the limit pass's `return "continue"` | | tests/acceptance/test_drive_loop_port.py:426 |
| tests/acceptance/test_drive_loop_port.py:428 | D:1241 one more note after "ended" | | tests/acceptance/test_drive_loop_port.py:428 |
| tests/acceptance/test_drive_loop_port.py:429 | D:1099 a "stopped: x" note on pass 3 (the class becomes stop) | | tests/acceptance/test_drive_loop_port.py:429 |

Notes on the re-run:
- Several breaks fail more rows than the row they are listed for. A row's failing line is the one its own subtest failed on:
  - `limit-note` fails :211 for every reset row.
  - `parse-none` fails :224 on each parsed row.
  - `meridian-a` fails :229 on four rows and :228 on the past row.
- The exec-before-release break first ran with the after-release branch still in place, and it passed. `RELEASE_LOCK` queues the marker during the release, so the old branch still restarted. In the working form of that alternative, the check moves before the release instead of being added before it. That form fails :362 for both queued rows.
- Model mutations (criterion 73) are on record in report 5. This pass changes only `_DATE`, which no model transition reads, and `test_drive_loop_model` passes at c0d43d91.

## Codegen, build, lint

- `codegen` and `build` are not set.
- `commands.lint` passed at c0d43d91: bash -n, py_compile, test_allow_coverage (20 OK), test_load_budget (8 OK), migration-check. shellcheck is not installed locally, and lint skips it with a note.
- `git diff --stat 4fe5e1c7 HEAD` shows only the two files above. `git status` is clean.

## Invariant check

- No owner answer is lost: upheld. File names and the restart path are unchanged (RestartTest, test_drive_loop pass).
- Merging stays gated: upheld. No `gh` call was added.
- Rules agree across agents: upheld. No prompt changed.
- Plugin paths stay portable: upheld. No call line changed.
- State upgrades are never skipped: upheld. No field, format, or layout changed.

## Unverified assumptions added

None.

## Defects fixed in code this ticket adds

- scripts/drive-loop.py `_DATE`: a reset text with a comma and no whitespace before the year (`Dec 21,2026 3pm`) was parsed. GNU `date -d` rejects it, so the shell waited the hour fallback. The new `reset_rows` row covers it (test_drive_loop_port.py:183, checked at :226).

## date -d forms the port does not parse

No change from report 5. Weekdays, `tomorrow`, zone names, numeric dates, and a bare 4-digit time all fall back to an hour, and these are filed in BACKLOG.md.

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: c0d43d91628ba961bcafa86ff45d2a005f34e32f
