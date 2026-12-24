# ENG-309 implementer report 9 (Rework 2, text)

- Ticket: ENG-309, Port drive-loop.sh to drive-loop.py. This pass fixes the one text item in Rework 2.
- Branch: `eng-309-port-drive-loop`
- Tip: `3f9b87acedcd7790244d520e5b2b4fa4daa2f9da`. This is one commit on top of the bounced tip c0d43d91.
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-309-port-drive-loop
- Own-commit check: skipped. The checkout had no `origin/eng-309-port-drive-loop` ref before the call. `checkout.py task` printed `reused ... c0d43d91`, so the tip did not move.

## Rework 2 fixes applied

- [x] scripts/drive-loop.py:473: I replaced comment lines 472-475 with the text the review gave, verbatim. The comment is now lines 472-476, so every line from `MONTHS` on moved down by one. `_DATE` is now at :481.

## Files touched

- scripts/drive-loop.py: the comment above `MONTHS` and `_DATE`. No code changed.
- tickets/ENG-309-port-drive-loop.md (state dir): ticked the Rework 2 box.

## Tests run

All passed:

| Run | Result |
|---|---|
| `python3 -m unittest discover -s tests/acceptance -p test_drive_loop_port.py` | 10 tests OK |
| `commands.unit` | 163 tests OK, 66 skipped (discord.py is missing; REPO.md Tooling gaps) |

The invariants these tests encode have not changed since report 7. For each reset text, the port waits what the archived `.sh` waits.

I added or edited no acceptance spec file in this pass. I did not run the whole acceptance suite; that run belongs to acceptance-test.

## Pre-existing tests edited

None.

## Doc claims

The changed comment, at scripts/drive-loop.py:472-476:

> The reset time of a usage-limit message, in a subset of the forms GNU `date -d` reads: a month-day (a month name or its 3-letter form, an optional year after a space, or after a comma with whitespace before or after it), a clock time (12-hour with am/pm, or 24-hour), or both in either order. Other forms date -d reads (weekdays, relative words, zone names, numeric dates) fall back to an hour from now here.

Code that makes each part true:
- **The year separator.** `_DATE` at drive-loop.py:481 uses `(?:\s*,\s+|\s+,?\s*)`. That accepts whitespace alone, a comma with whitespace after it, or whitespace before an optional comma.
- **Month names.** The `MONTHS` table is at :476.
- **Rows that check the parse.** The `reset_rows` rows in tests/acceptance/test_drive_loop_port.py cover the 12-hour time, the time with minutes, and both comma forms. They are checked at :226 and :229.
- **The hour fallback.** It is in `parse_reset`.

## Pinned outputs

None.

## Mutation checks

`mutation-items.py` run the table was built from:

`at 3f9b87acedcd7790244d520e5b2b4fa4daa2f9da 4abaf6b2f32a85bd`

Why the breaks carry over:
- The content hash `4abaf6b2f32a85bd` and the item list are the same as at c0d43d91 (report 7). No test file changed.
- This pass changes only a comment in `scripts/drive-loop.py`, so every break has the same effect as before. I re-ran no breaks.
- Every `D:` line at or after the old line 476 is one higher in this table than in report 7, to match the added comment line. For example, `_DATE` moved from D:480 to D:481. Rows that cite other files are unchanged.
- The breaks ran in the `mutate-ENG-309` scratch during report 7. That scratch was made with `checkout.py scratch "$PROJECT_DIR" mutate-ENG-309 eng-309-port-drive-loop eng-309-port-drive-loop` and needed no provisioning, since the code is stdlib only. It was then removed. No scratch was made in this pass.

`tree-record.py` on the task checkout:
- Before the edit (at c0d43d91, clean): status listing empty; `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
- After the commit (at 3f9b87ac, clean): status listing empty; `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`.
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
| tests/acceptance/test_drive_loop.py:547 | D:705 request-write message prints `"drive-loop.sh"` instead of `NAME` | | tests/acceptance/test_drive_loop.py:547 |
| tests/acceptance/test_drive_loop.py:2032 | D:705 the same | | tests/acceptance/test_drive_loop.py:2032 |
| tests/acceptance/test_drive_loop_port.py:104 | scripts/plugin.py:45 returns `["python3", py]` instead of `sys.executable` | | tests/acceptance/test_drive_loop_port.py:108 |
| claim tests/acceptance/test_drive_loop_port.py:104 "resolves to its py" | scripts/plugin.py:45 returns `"python3"` | | tests/acceptance/test_drive_loop_port.py:108 |
| claim tests/acceptance/test_drive_loop_port.py:104 "no shell script is left" | restore `scripts/drive-loop.sh` from origin/main | | tests/acceptance/test_drive_loop_port.py:109 |
| tests/acceptance/test_drive_loop_port.py:108 | scripts/plugin.py:45 returns `"python3"` | | tests/acceptance/test_drive_loop_port.py:108 |
| tests/acceptance/test_drive_loop_port.py:109 | restore `scripts/drive-loop.sh` from origin/main | | tests/acceptance/test_drive_loop_port.py:109 |
| tests/acceptance/test_drive_loop_port.py:115 | D:805 `fcntl.flock` changed to `fcntl.lockf` | lockf (POSIX record lock) instead of flock | tests/acceptance/test_drive_loop_port.py:128 (py holds rows); tests/acceptance/test_drive_loop_port.py:131 (sh holds rows) |
| claim tests/acceptance/test_drive_loop_port.py:115 "each form" | D:805 `fcntl.lockf`: both directions fail | lockf instead of flock | tests/acceptance/test_drive_loop_port.py:128 (py holds); tests/acceptance/test_drive_loop_port.py:131 (sh holds) |
| claim tests/acceptance/test_drive_loop_port.py:115 "refuses" | D:811 refusal message changed to "loop running for %s" | | tests/acceptance/test_drive_loop_port.py:131 |
| claim tests/acceptance/test_drive_loop_port.py:115 "while the other holds the flock" | D:805 `fcntl.lockf` | lockf instead of flock | tests/acceptance/test_drive_loop_port.py:131 |
| tests/acceptance/test_drive_loop_port.py:122 | [sh holds, ()] D:811 message changed; [sh holds, --from-answer] D:808 `touch(self.rerun)` dropped; [py holds, ()] and [py holds, --from-answer] D:805 flock replaced by `pass` | | tests/acceptance/test_drive_loop_port.py:131; tests/acceptance/test_drive_loop_port.py:132; tests/acceptance/test_drive_loop_port.py:128 |
| tests/acceptance/test_drive_loop_port.py:128 | D:805 flock replaced by `pass` | | tests/acceptance/test_drive_loop_port.py:128 |
| tests/acceptance/test_drive_loop_port.py:131 | D:811 message changed to "loop running for %s" | | tests/acceptance/test_drive_loop_port.py:131 |
| tests/acceptance/test_drive_loop_port.py:132 | D:808 `touch(self.rerun)` dropped | | tests/acceptance/test_drive_loop_port.py:132 |
| tests/acceptance/test_drive_loop_port.py:133 | D:811 the refused loop first runs one stub session (`child([self.claude, "-p", "x"])`) | | tests/acceptance/test_drive_loop_port.py:133 |
| tests/acceptance/test_drive_loop_port.py:135 | D:1262 before closing, `end()` starts `/bin/sleep 8` with `pass_fds=(flock_fd,)` | | tests/acceptance/test_drive_loop_port.py:135 |
| tests/acceptance/test_drive_loop_port.py:146 | D:805 flock replaced by `pass` | | tests/acceptance/test_drive_loop_port.py:146 |
| tests/acceptance/test_drive_loop_port.py:147 | D:833 lock `release` right after acquire | | tests/acceptance/test_drive_loop_port.py:147 |
| tests/acceptance/test_drive_loop_port.py:152 | D:835 the handler loop installs SIGTERM only | | tests/acceptance/test_drive_loop_port.py:157 |
| claim tests/acceptance/test_drive_loop_port.py:152 "each signal" | [SIGTERM] D:835 SIGHUP only; [SIGHUP] D:835 SIGTERM only; [SIGINT] D:191 `if False:` makes SIGINT fatal at once | SIGINT fatal at once instead of bash's deferral | tests/acceptance/test_drive_loop_port.py:157 (TERM, HUP); tests/acceptance/test_drive_loop_port.py:158 (INT) |
| claim tests/acceptance/test_drive_loop_port.py:152 "during a session" | D:833 release right after acquire, so no lock is held during the session | | tests/acceptance/test_drive_loop_port.py:147 |
| tests/acceptance/test_drive_loop_port.py:154 | [SIGTERM] D:835 SIGHUP only; [SIGHUP] D:835 SIGTERM only; [SIGINT] D:191 `if False:` | | tests/acceptance/test_drive_loop_port.py:157; tests/acceptance/test_drive_loop_port.py:157; tests/acceptance/test_drive_loop_port.py:158 |
| tests/acceptance/test_drive_loop_port.py:157 | D:835 SIGTERM only (a HUP leaves the manager lock held) | | tests/acceptance/test_drive_loop_port.py:157 |
| tests/acceptance/test_drive_loop_port.py:158 | D:191 `if False:`: SIGINT fatal at once, rc -2 against the shell's 0, locks free | | tests/acceptance/test_drive_loop_port.py:158 |
| tests/acceptance/test_drive_loop_port.py:207 | D:1123 the limit branch's `return "redo"` replaced by `raise Stop(3)` | | tests/acceptance/test_drive_loop_port.py:207 |
| tests/acceptance/test_drive_loop_port.py:208 | D:1123 the limit branch's `return "redo"` changed to `return "continue"` (the limit pass counts toward the cap) | | tests/acceptance/test_drive_loop_port.py:208 |
| tests/acceptance/test_drive_loop_port.py:211 | D:1119 note changed to "pass %d hit the limit; paused until %s" | | tests/acceptance/test_drive_loop_port.py:211 |
| tests/acceptance/test_drive_loop_port.py:216 | D:489 `parse_reset` returns None at once | | tests/acceptance/test_drive_loop_port.py:224 |
| claim tests/acceptance/test_drive_loop_port.py:216 "reset text waits" | D:489 `parse_reset` returns None at once | | tests/acceptance/test_drive_loop_port.py:224 |
| tests/acceptance/test_drive_loop_port.py:218 | [12-hour time] D:514 meridian `startswith("a")`; [time with minutes] D:510 minute set to 0; [month-day without a comma] D:503 day + 1; [month-day with a comma] D:484 first form gets `,?` after the date; [month-day year with no space after the comma] D:481 old separator `(?:\s*,\s*\|\s+)`; [parenthesized zone] D:530 the `resets` regex keeps `(`; [unparseable text] D:496 a no-match returns now + 600; [past today] D:537 rollover `t += 86400` dropped | comma forms accepted (the month-day comma row, and the old separator for the no-space row) | tests/acceptance/test_drive_loop_port.py:229; tests/acceptance/test_drive_loop_port.py:229; tests/acceptance/test_drive_loop_port.py:229; tests/acceptance/test_drive_loop_port.py:226; tests/acceptance/test_drive_loop_port.py:226; tests/acceptance/test_drive_loop_port.py:224; tests/acceptance/test_drive_loop_port.py:226; tests/acceptance/test_drive_loop_port.py:228 |
| tests/acceptance/test_drive_loop_port.py:224 | D:489 `parse_reset` returns None at once | | tests/acceptance/test_drive_loop_port.py:224 |
| tests/acceptance/test_drive_loop_port.py:226 | D:535 fallback `now + 7200` | | tests/acceptance/test_drive_loop_port.py:226 |
| tests/acceptance/test_drive_loop_port.py:228 | D:537 `t += 86400` rollover dropped | | tests/acceptance/test_drive_loop_port.py:228 |
| tests/acceptance/test_drive_loop_port.py:229 | D:510 minute set to 0 | | tests/acceptance/test_drive_loop_port.py:229 |
| tests/acceptance/test_drive_loop_port.py:240 | D:1246 `raise Stop(self.status or 3)` | | tests/acceptance/test_drive_loop_port.py:240 |
| tests/acceptance/test_drive_loop_port.py:248 | D:902 `*self.mcp_args` dropped from the pass session's claude argv | | tests/acceptance/test_drive_loop_port.py:259 |
| claim tests/acceptance/test_drive_loop_port.py:248 "both forms pass the same session flags" | D:902 `*self.mcp_args` dropped | | tests/acceptance/test_drive_loop_port.py:259 |
| tests/acceptance/test_drive_loop_port.py:254 | [installed with a foreign plugin] D:850 foreign plugins mapped to True; [plugin dir, no other plugin] D:855 `--plugin-dir` dropped | | tests/acceptance/test_drive_loop_port.py:259; tests/acceptance/test_drive_loop_port.py:259 |
| tests/acceptance/test_drive_loop_port.py:257 | D:162 `guards` order reversed | | tests/acceptance/test_drive_loop_port.py:257 |
| tests/acceptance/test_drive_loop_port.py:259 | D:902 `*self.mcp_args` dropped | | tests/acceptance/test_drive_loop_port.py:259 |
| tests/acceptance/test_drive_loop_port.py:284 | D:567 the renewer returns after its first renew | | tests/acceptance/test_drive_loop_port.py:298 |
| claim tests/acceptance/test_drive_loop_port.py:284 "renews" | D:567 one renew, then the thread returns | | tests/acceptance/test_drive_loop_port.py:298 |
| claim tests/acceptance/test_drive_loop_port.py:284 "reach a lock replaced mid run" | D:554 and D:567: the Renewer copies the scripts dir at start and renews through that pinned `lock.py` | lock pinned at start instead of resolved per call | tests/acceptance/test_drive_loop_port.py:298 |
| tests/acceptance/test_drive_loop_port.py:292 | D:1246 `raise Stop(self.status or 3)` | | tests/acceptance/test_drive_loop_port.py:292 |
| tests/acceptance/test_drive_loop_port.py:294 | D:815 owner prefix `loop-` | | tests/acceptance/test_drive_loop_port.py:294 |
| tests/acceptance/test_drive_loop_port.py:298 | D:567 return after the first renew | | tests/acceptance/test_drive_loop_port.py:298 |
| tests/acceptance/test_drive_loop_port.py:299 | D:567 renew with owner `"x"` | | tests/acceptance/test_drive_loop_port.py:299 |
| tests/acceptance/test_drive_loop_port.py:301 | D:165 `RENEW_EVERY = 19` | | tests/acceptance/test_drive_loop_port.py:301 |
| tests/acceptance/test_drive_loop_port.py:302 | D:1252 `end()` forks a child that closes stdio and lingers 8 s | | tests/acceptance/test_drive_loop_port.py:302 |
| tests/acceptance/test_drive_loop_port.py:303 | D:1263 `/bin/sleep 8` started with `pass_fds=(self.flock_fd,)` before `close_flock()` | | tests/acceptance/test_drive_loop_port.py:303 |
| tests/acceptance/test_drive_loop_port.py:304 | D:1253 the release in `end()` replaced by `release_rc = 0` | | tests/acceptance/test_drive_loop_port.py:304 |
| tests/acceptance/test_drive_loop_port.py:310 | D:805 and D:227: the flock fd is set inheritable, and Popen gets `close_fds=False` | children inherit the descriptor | tests/acceptance/test_drive_loop_port.py:316 |
| claim tests/acceptance/test_drive_loop_port.py:310 "sessions hold no lock descriptor" | D:992 and D:227: the discovery fd is set inheritable, and Popen gets `close_fds=False` | | tests/acceptance/test_drive_loop_port.py:316 |
| tests/acceptance/test_drive_loop_port.py:313 | D:1246 `raise Stop(self.status or 3)` | | tests/acceptance/test_drive_loop_port.py:313 |
| tests/acceptance/test_drive_loop_port.py:315 | D:1237 `if self.passes:` changed to `if False:` (no pass after discovery) | | tests/acceptance/test_drive_loop_port.py:315 |
| tests/acceptance/test_drive_loop_port.py:316 | D:805 and D:227: the flock fd is inheritable, `close_fds=False` | | tests/acceptance/test_drive_loop_port.py:316 |
| tests/acceptance/test_drive_loop_port.py:317 | D:1253 `release_rc = 0` (no release) | | tests/acceptance/test_drive_loop_port.py:317 |
| tests/acceptance/test_drive_loop_port.py:341 | D:1252 and D:1267: the rerun check and `execvp` moved before the manager-lock release, and the after-release branch made `elif False:` | exec before release | tests/acceptance/test_drive_loop_port.py:362 |
| claim tests/acceptance/test_drive_loop_port.py:341 "restart" | D:1252 and D:1267: exec before release | exec before release | tests/acceptance/test_drive_loop_port.py:362 |
| tests/acceptance/test_drive_loop_port.py:344 | [(), queued] D:1275 `if not restart:` changed to `if True:`; [--lean, queued] D:1271 `--lean` dropped; [(), not queued] D:1267 `elif True:` | | tests/acceptance/test_drive_loop_port.py:357; tests/acceptance/test_drive_loop_port.py:364; tests/acceptance/test_drive_loop_port.py:360 |
| tests/acceptance/test_drive_loop_port.py:357 | D:1275 `if True:`: "cannot start again", rc 1 | | tests/acceptance/test_drive_loop_port.py:357 |
| tests/acceptance/test_drive_loop_port.py:358 | D:1281 one stub session runs before the exec | | tests/acceptance/test_drive_loop_port.py:358 |
| tests/acceptance/test_drive_loop_port.py:360 | D:1267 `elif True:` (a restart without a marker) | | tests/acceptance/test_drive_loop_port.py:360 |
| tests/acceptance/test_drive_loop_port.py:362 | D:1283 `os.execvp(restart[0], restart)` replaced by `pass` | | tests/acceptance/test_drive_loop_port.py:362 |
| tests/acceptance/test_drive_loop_port.py:364 | D:1271 `--lean` dropped from the restart argv | | tests/acceptance/test_drive_loop_port.py:364 |
| tests/acceptance/test_drive_loop_port.py:369 | D:656 `suffix > 999` (the loop runs on with a `_100` log) | | tests/acceptance/test_drive_loop_port.py:377 |
| claim tests/acceptance/test_drive_loop_port.py:369 "no free log name" | D:656 `suffix > 999` | | tests/acceptance/test_drive_loop_port.py:377 |
| claim tests/acceptance/test_drive_loop_port.py:369 "names the loop" | D:657 the message prints `"drive-loop"` instead of `NAME` | | tests/acceptance/test_drive_loop_port.py:379 |
| tests/acceptance/test_drive_loop_port.py:377 | D:656 `suffix > 999` | | tests/acceptance/test_drive_loop_port.py:377 |
| tests/acceptance/test_drive_loop_port.py:378 | D:659 `raise Stop(2)` | | tests/acceptance/test_drive_loop_port.py:378 |
| tests/acceptance/test_drive_loop_port.py:379 | D:657 `"drive-loop"` instead of `NAME` | | tests/acceptance/test_drive_loop_port.py:379 |
| tests/acceptance/test_drive_loop_port.py:381 | D:720 `release_on_exit` skips the release | | tests/acceptance/test_drive_loop_port.py:381 |
| tests/acceptance/test_drive_loop_port.py:395 | D:253 `hm()` first runs `subprocess.run(["date"])` | | tests/acceptance/test_drive_loop_port.py:420 |
| claim tests/acceptance/test_drive_loop_port.py:395 "a full run" | D:1123 the limit pass's `return "continue"` (pass numbering shifts) | | tests/acceptance/test_drive_loop_port.py:426 |
| claim tests/acceptance/test_drive_loop_port.py:395 "without them" | D:253 `hm()` runs `date` | | tests/acceptance/test_drive_loop_port.py:420 |
| tests/acceptance/test_drive_loop_port.py:420 | D:253 `hm()` runs `date` | | tests/acceptance/test_drive_loop_port.py:420 |
| tests/acceptance/test_drive_loop_port.py:421 | D:1246 `raise Stop(self.status or 3)` | | tests/acceptance/test_drive_loop_port.py:421 |
| tests/acceptance/test_drive_loop_port.py:424 | D:1119 note changed to "pass %d hit the limit; paused until %s" | | tests/acceptance/test_drive_loop_port.py:424 |
| tests/acceptance/test_drive_loop_port.py:426 | D:1123 the limit pass's `return "continue"` | | tests/acceptance/test_drive_loop_port.py:426 |
| tests/acceptance/test_drive_loop_port.py:428 | D:1242 one more note after "ended" | | tests/acceptance/test_drive_loop_port.py:428 |
| tests/acceptance/test_drive_loop_port.py:429 | D:1100 a "stopped: x" note on pass 3 (the class becomes stop) | | tests/acceptance/test_drive_loop_port.py:429 |

## Codegen, build, lint

- `codegen` and `build` are not set.
- `commands.lint` passed at 3f9b87ac. It ran bash -n, py_compile, shellcheck (installed now), test_allow_coverage (20 OK), test_load_budget (8 OK), and migration-check.
- `git diff --stat c0d43d91 HEAD` shows only scripts/drive-loop.py (4 insertions, 3 deletions). `git status` is clean.

## Invariant check

All upheld. This pass changes only a comment, so no behavior, file name, `gh` call, prompt, call line, field, format, or layout changed.

## Unverified assumptions added

None.

## Defects fixed in code this ticket adds

- scripts/drive-loop.py:472: the comment said "after a space or a comma". It now states the comma forms `_DATE` accepts. This is a text-only fix, so no test changed.

## Out-of-scope findings

None.

## Verdict

verdict: needs_review
tip: 3f9b87acedcd7790244d520e5b2b4fa4daa2f9da
