# ENG-135: Run discovery at drive-loop start and start no session on a drained pick

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M3
- **Priority**: high
- **Risk**: high
- **Invariants**: Merging stays gated (`scripts/**` matches `scripts/drive-loop.sh` and `scripts/next.sh`; the loop-start session runs `manage discover`, which opens, un-drafts, and merges nothing); Rules agree across agents (`commands/manage.md` Mode `next` rule 4, Lean, Mode `drive`, Files, and Fresh-session loop, and `pipelines/discovery.md`, must agree on who schedules discovery and on when the loop starts no session); Plugin paths stay portable (`commands/manage.md` and `pipelines/discovery.md` name plugin files only as `${CLAUDE_PLUGIN_ROOT}/...`)
- **Unverified assumptions**: the Bash tool in a `claude -p` session inherits the session env, so the manager's in-session `next.sh` call sees `CODE_FACTORY_DRIVE_PASS=1` (already relied on by `lock.sh release` in drive passes; the tests run `next.sh` with the env set directly); a headless `claude -p "/code-factory:manage <slug> discover"` session runs Mode `discover` and its `init` event lists `code-factory:manage` in `slash_commands` as a `drive once` session does (the test stub fakes the session)
- **LOC estimate**: 150 (`scripts/drive-loop.sh` about 95: header comment, the discovery flock and due check, the discover session and its log lines, the noplugin stop, the `drained` branch beside `wait`, the pre-pass env prefix; `scripts/next.sh` about 25: header, rule 4 guard, lean `drained` conditions, one untagged-item rule; `commands/manage.md` about 18; `pipelines/discovery.md` about 4; `docs/guide.md` about 8; tests and CHANGELOG excluded)
- **Depends on**: ENG-131, ENG-133
- **On merge**: none
- **Source**: MILESTONES.md M3.2, M3.4, and M3.3's no-double-run part; design/M3.md C4, Behavior rules "loop start", "loop-start discovery", "pass loop", "next.sh", and "discovery schedule" rows, Defaults; plan M3 outline C, design questions 6, 7, 8, 9 (proposed answers adopted); GitHub issue #132

## Context

Today `next.sh` rule 4 makes a due discovery scanner a forced `discover` pick ahead of ticket work, so in a drive loop a scan takes a whole pass and the bot's hourly trigger competes with delivery for the lock, and a `--lean` loop still starts a claude session on `pick: drained`. This ticket moves discovery in a drive loop to one `manage discover` session at loop start, under the manager lock and a repo-level discovery flock, makes `next.sh` skip rule 4 inside drive-loop sessions, and makes the loop start no session on `drained`, with `drained` printed only when nothing that a pass could act on (an answered board item, open PRs, an untagged backlog item with a free board slot) remains. Rule-4 skip and loop-start discovery ship together: alone, the skip would leave a loop that never scans, and loop-start discovery alone would still let passes pick `discover`.

## Scope

Code read at `origin/main` `9920532`; `scripts/drive-loop.sh` and `commands/manage.md` as ENG-133 and ENG-131 leave them (Scope of each): every claude session goes through `run_claude <prompt>`, which removes the cap marker before the session and sets `CODE_FACTORY_DRIVE_PASS=1`, `CODE_FACTORY_DRIVE_STREAM`, `CODE_FACTORY_DRIVE_CONTEXT_CAP`, and `ENABLE_CLAUDEAI_MCP_SERVERS=false`; `summarize` gives the status, cost, `context=` peak, and the `init` extras; the pass loop logs the `cap:`, cap `issue:`, and extras `issue:` lines after each pass; manage.md Files holds the cap checkpoint rule.

1. **`scripts/next.sh`** (design C4):
   - New env input `CODE_FACTORY_DRIVE_PASS`. When it is exactly `1`, the pick form (plain and `lean`) does not run `discovery.sh due`, and rule 4 never matches; rules 1 to 3 and 5 onward, `report`, and `gaps` are unchanged. Unset or any other value keeps today's rule 4. The pick lines and exit codes are unchanged.
   - **Lean `drained`**: print `pick: drained`, `forced: no` only when none of these holds: an answered board item; `checkpoint.json` `openPRs` non-empty; an untagged BACKLOG.md item while `$B free` (`board.py ... free`) prints `none` or a number above 0. When one holds, print `pick: run`, `forced: no`, `why: lean: no low-risk work; pass for <...>`, the `<...>` naming each condition that holds (the answered `Q<n>` ids, open PRs, untagged backlog items); the existing lean deferral notes still follow. A missing `QUESTIONS.md` (`free` prints nothing) is no free slot (design question 8): a lean loop without a board leaves untagged items to a full pass.
   - **One untagged-item rule** for the lean `drained` test and the existing `wait` test (the `blocked` branch): a BACKLOG.md line starting `- ` on which the tag rule rules 3 and 5 use (`TAG`, a known tag anywhere on the line) finds no tag. Today's `wait` test uses a separate regex (`^- ` not followed by `(`), which counts `- see page (debug) blank` as untagged and `- (maybe) idea` as tagged; in a lean pass the first, deferred, would turn `drained` into a pass that can do nothing. For `wait` the change matters only for a bullet whose known tag is not leading, or a leading parenthesis that is not a known tag.
   - Header comment: the env input and what it skips, the new `drained` rule and the `run` form it prints instead, and the untagged-item rule.
2. **`scripts/drive-loop.sh`** (design Behavior rules "loop start", "loop-start discovery", "pass loop"):
   - **Order at start**: option parsing and cap validation, loop flock, manager lock, renewer, debounce (`--from-answer`), log and plugin args (all as today and in ENG-133), then a yield check, then loop-start discovery, then the pass loop. When `lock.sh yield-requested` reports a live request at the yield check, log the existing `stopped before pass 1: ...` line and end as today's pass-loop yield does (exit 0, no queued-answer restart) with no discovery.
   - **Discovery flock**: `discovery-<fkey>.lock` in the per-user state dir (`$state`, beside `drive-<key>.*`), `<fkey>` the first 16 hex digits of the SHA-1 of the factory dir's real path (the factory dir is the project dir's grandparent, as `fingerprint` already derives it; same derivation as `<key>`). Taken with a non-blocking `flock -n` on a descriptor the loop opens, held through the due check and the session, then released by closing it. The lock file is created when absent and reused when present (a flock leaves no stale state). The claude session does not inherit that descriptor, so a process the session leaves running cannot hold the repo's discovery lock after the loop releases it.
     - Busy: log `discovery: skipped (another loop of this repo holds the discovery lock)` and go to the passes, with no due check.
     - The path cannot be opened or locked for another reason (a directory, a permission error): log `issue: discovery lock unusable (<path>); discovery skipped` and go to the passes. The path is left as it is.
   - **Due check** under the flock: `bash "$plugin_root/scripts/discovery.sh" due "$factory"`. Exit 1: log `discovery: not due`. Exit 0: run the session below. Any other exit: log `issue: discovery.sh due exited <rc>; discovery skipped`, go to the passes. (At the base, a factory with no `REPO.md` makes `due` exit 2; an example of a way to reach this branch.)
   - **Discover session**: `phase "drive-loop discovery <scanners space-separated>"`, then `run_claude "/code-factory:manage <slug> discover"`, the same prompt in a `--lean` loop (`discover` takes no `lean`). It runs with the loop's exported `CODE_FACTORY_LOCK_OWNER` and `run_claude`'s `CODE_FACTORY_DRIVE_PASS=1`, so `discover` mode re-enters the loop's manager lock and its release leaves it in place. After it, `summarize` and `add_cost` as for a pass, then log `discovery: <status> due=<scanners joined with ,> total=<shown> <summarize's session=... cost=... turns=... context=...[ error=...] | headline>` (design C2; `due=` from `discovery.sh due`'s stdout, one scanner per line, joined with `,`, design question 9). The cap marker, cap `issue:`, and extras `issue:` lines follow with `discovery` in place of `pass <n>`: `cap: discovery ended at context <tokens> (cap <cap>)`, `issue: discovery passed the context cap (<peak> >= <cap>) without stopping at a checkpoint`, `issue: discovery loaded more than code-factory: plugins <names|none>; mcp <names|none>`.
   - The discover session does not count toward `CODE_FACTORY_DRIVE_MAX`, `failed`, `limit_waits`, `skipped`, `capped`, or any pass's fingerprint (pass 1 takes its `before` fingerprint after discovery); its cost is in the loop total and in every later `total=`.
   - **Session outcomes**: `ok`: go to the passes. `error` (a CLI error, an error result, no result, or a usage limit): the `discovery:` line carries `error=`; no retry, no wait; go to the passes, where pass 1's usage-limit handling applies. `noplugin`: log `stopped: discovery session failed (noplugin); answers are still waiting`, touch `$rerun`, set status 1, run no pass, and leave through the normal end (the `total cost:` line, `ended`, the log path on stdout), which skips the queued-answer restart because the status is non-zero (design question 6).
   - **Pass loop**: the pre-pass call becomes `CODE_FACTORY_DRIVE_PASS=1 bash "$plugin_root/scripts/next.sh" ...`, the env set for that command only (the loop's own `lock.sh release` must still release, so it is not exported). A `pick: drained` (printed only by `next.sh lean`) is handled as `pick: wait` is today: log `pass <n> not run: next.sh pick drained (<why>)` and leave the loop with status 0 and the queued-answer restart check; no session starts.
   - A due scanner that comes due mid-loop is not run in this loop; the next loop start, including the queued-answer `exec` re-start, checks again.
   - Header comment: loop-start discovery (order, the flock and its path, the line forms, the noplugin stop, that it does not count as a pass), the `drained` skip beside `wait`, and the pre-pass env. Replace the sentence about `pick: wait` rather than adding a second one.
3. **`commands/manage.md`**:
   - Mode `next` step 2, the `discovery.sh due` rule: in a drive-loop session (`CODE_FACTORY_DRIVE_PASS=1`) `next.sh` skips it, because `drive-loop.sh` runs due scanners at its start; elsewhere (interactive `next`, single-session `drive`) it stands.
   - **Lean**, Picks bullet: `pick: drained` is printed where the plain form prints `continue` only when no answered board item, no open PR, and no untagged backlog item with a free slot remains; otherwise the pick is `run`, so reconcile, answer routing, and triage still run. `drive-loop.sh --lean` starts no session on `drained`.
   - Mode `drive` table, the `discover` row: a `drive-loop.sh` pass never picks it (the loop runs due scanners at its start); single-session `drive` and `drive once` outside the loop still do.
   - Files, the cap checkpoint paragraph (ENG-131): it ends a capped pass through the run log and the Final summary order, which a loop-start `discover` session does not have (Mode `discover` keeps no run log). Add the discover-session rule: in a `discover` session with `CODE_FACTORY_DRIVE_PASS=1`, the checkpoint before the scanner group on exit 3 launches no scanner and records none (they stay due for the next loop start), skips the remaining discover steps, and ends as Mode `discover` ends (the closing board check, a commit only when the session changed state, `$L release`), the session's final message saying in its first line that it ended at the context cap, with the tokens and the cap, so the drive log's `discovery:` headline shows it; on exit 1, 2, or a denied call it continues and the final message names the exit. The loop logs the `cap:` line from the marker (item 2).
   - Fresh-session loop: statements made incomplete: what the loop does before its first pass (it now runs due discovery scanners once, in one `manage discover` session under the manager lock and the repo's discovery lock, skipped when another loop of the repo holds that lock; passes never pick `discover`), and when it starts no session (it states none today; `pick: wait`, and `pick: drained` in a `--lean` loop, end the loop with no session).
   - Every other statement in `commands/`, `agents/`, `pipelines/`, `references/` of when `discover` is picked or when the loop starts no session agrees (the search at writing found only the statements above and `pipelines/discovery.md`).
4. **`pipelines/discovery.md`**: Mode `discover`'s "`next` picks it when `$D due` exits 0" becomes untrue in a drive loop (the loop start runs it; rule 4 picks it elsewhere). Step 3's "the next pass retries" a failed scanner becomes untrue in a drive loop (the next loop start does). The watermark sentence naming "the bot's hourly check" stays for the ticket that removes that check (outline D).
5. **`docs/guide.md`**:
   - Flow table: the `LOOP` row's scripts gain `discovery.sh`; the `NEXT` row's "`next.sh`, which runs `discovery.sh due`" becomes untrue in a drive-loop session.
   - Flow diagram: no edge shows the loop running discovery itself; add one from `LOOP` to `DISC` at loop start. The `CRON` node stays for outline D.
   - Discovery paragraph: "`next` runs the due ones first" becomes untrue for a drive loop (it runs them at its start, once). The hourly-check sentence stays for outline D.
   - Drive-loop paragraph (ENG-133 owns its plugin and cap sentences): "When `scripts/next.sh` prints `pick: wait` ... starts no claude session" gains `drained` for a `--lean` loop and loop-start discovery; the Lean paragraph's "A lean drive ends as drained when nothing a lean pass can do remains" becomes incomplete (drained now needs no answered item, open PR, or untagged item with a free slot, and the loop starts no session on it).
6. **Tests**:
   - `tests/acceptance/test_next.py`: new rows for the env and the lean `drained` conditions (criteria below). Existing tests: the search found `test_due_discovery_forces_discover` (runs with no env, as the fixture strips `CODE_FACTORY_DRIVE_PASS`) and the lean tests that expect `drained` with no board, no `openPRs`, and only leading-tag or no backlog bullets; each keeps its assertions.
   - `tests/acceptance/test_drive_loop.py`: the stub (with ENG-133's argv recording) tells a discover call from a pass by its prompt; new cases per the criteria. Existing tests: `DriveLoopTest.drive` turns every scanner off, so every existing case now logs `discovery: not due` and makes no discover call; the search found no test that pins the whole log, a line count, or a line index. `LeanLoopTest.test_lean_loop_stops_after_one_unchanged_pass` asserts one lean pass on a `drained` pick, the behavior this ticket changes: it gets the new expectation (no pass, the `not run ... drained` line, no session). Every other test keeps its assertions; one that the change makes depend on a setting keeps that setting in its setup.
7. **`CHANGELOG.md`** `## Unreleased`: one entry.

No new prompt call to a script: the discover session makes the calls a drive pass that picks `discover` makes today, under the same base allow group; the loop's own `discovery.sh` and `next.sh` calls run outside claude permissions.

Overlap with tickets in flight (rebase onto whichever merges first):
- ENG-131 (dependency, `draft`): manage.md Files cap checkpoint paragraph (this ticket adds the discover-session rule to it), `docs/guide.md` flow table `LOOP` row.
- ENG-133 (dependency, `draft`): `scripts/drive-loop.sh` (`run_claude`, `summarize`, the after-session lines this ticket reuses for discovery), `tests/acceptance/test_drive_loop.py` stub, manage.md Fresh-session loop, the `docs/guide.md` drive-loop paragraph.
- ENG-132 (`draft`): manage.md Lean "Gates on a low row" bullet, next to the Picks bullet this ticket edits; `docs/guide.md`.
- ENG-123 (`in_progress`): manage.md Rebases, `docs/guide.md` flow table and agents table, `CHANGELOG.md`.
- ENG-128 (`in_progress`): manage.md Mode `drive` Handoffs, the `docs/guide.md` section holding the drive-loop paragraph, `CHANGELOG.md`.
- ENG-129 (`in_progress`), ENG-130 (`needs_spec`), ENG-134 (`draft`): `CHANGELOG.md` only.
- Outline D (not yet a ticket; removes the bot's `discovery_loop`) depends on this ticket and edits `docs/guide.md`'s `CRON` node and hourly sentence and `pipelines/discovery.md`'s watermark sentence, which this ticket leaves.

**Out of scope:** removing `bot/run.py` `discovery_loop` and its tests, the guide's `CRON` node and hourly sentence, and the watermark sentence in `pipelines/discovery.md` (outline D); `run_claude`, the cap marker mechanics, and `summarize`'s fields (ENG-133); `scripts/pass-context.sh` and the pass checkpoint rule itself (ENG-131); the discovery flock for interactive `manage discover` (design Defaults: not taken there); discovery in single-session `drive` (rule 4 stays); running a scanner that comes due mid-loop; `scripts/control.py` (it counts only `pass <n>: ` lines, and reads a `stopped:` line as the outcome as it does today); a migration (no `REPO.md` field, state file format, or state dir layout changes; the discovery lock is a new file in the per-user state dir, outside the factory state dir).

## Diagrams

Crosses components (`drive-loop.sh`, `discovery.sh`, `next.sh`, the claude sessions) and changes the drive loop's control flow.

```mermaid
flowchart TD
  subgraph read
    Y{"lock.sh yield-requested"} -->|live| YS["stopped before pass 1; exit 0, no discovery"]
    Y -->|none| F{"flock -n discovery-fkey.lock"}
    F -->|busy| SK["discovery: skipped"]
    F -->|unusable| UI["issue: discovery lock unusable"]
    F -->|held| D{"discovery.sh due factory"}
    D -->|exit 1| ND["discovery: not due"]
    D -->|other exit| DI["issue: discovery.sh due exited rc"]
  end
  subgraph act
    D -->|"exit 0: scanners"| RC["run_claude: manage slug discover (lock owner, DRIVE_PASS=1, no inherited flock fd)"]
    RC -->|"exit 3 at scanner checkpoint"| NS["no scanner launched, none recorded, end as Mode discover"]
  end
  subgraph record
    RC --> DL["discovery: status due=a,b total= ... ; cap: / issue: lines with discovery"]
    NS --> DL
    DL -->|noplugin| STOP["stopped: discovery session failed (noplugin); touch rerun; exit 1 via normal end"]
    DL -->|ok or error| R["release discovery flock"]
    SK --> P
    UI --> P
    ND --> R
    DI --> R
    R --> P
  end
  subgraph passes
    P["CODE_FACTORY_DRIVE_PASS=1 next.sh [lean]: no rule 4"] -->|"wait or drained"| NR["pass n not run: next.sh pick ...; status 0, restart check"]
    P -->|other| PASS["run_claude: manage slug drive once[ lean]"]
    PASS --> P
  end
```

## Acceptance criteria

- [ ] `test_next.py`: with a scanner due and a tagged standalone item, `CODE_FACTORY_DRIVE_PASS=1` gives `pick: run` in both the plain and `lean` forms, and the same state without the env gives `pick: discover`, `forced: yes`; a value other than `1` (for example `0`) also gives `discover`. A test fails if rule 4 is skipped for any non-empty value, or is not skipped under `1`.
- [ ] With `CODE_FACTORY_DRIVE_PASS=1`, `next.sh` does not run `discovery.sh due` (a test observes a side effect of the due check, for example a `gh` stub recording the `issue list` call `due` makes for a `standalone` scanner whose interval has not passed, and sees none); without the env the same setup makes the call.
- [ ] `next.sh lean` with no low-risk row and no tagged item: each of an answered board item, a non-empty `openPRs`, and an untagged backlog item with a free slot alone gives `pick: run`, `forced: no`, and a `why:` naming that condition; none of them gives `pick: drained`. For the untagged item, `free` `0` and a missing `QUESTIONS.md` give `drained`, while a positive `free` and `none` give `run`. A test fails if any one condition is dropped, or if `free` `0` counts as a slot.
- [ ] The `drained` test and the `wait` test count untagged items by the one rule of Scope item 1: a bullet whose only known tag is not leading (a deferred `- see page (debug) blank` under `lean` with a free slot) is not untagged, so `lean` stays `drained`; a bullet with an unknown parenthesis (`- (maybe) idea`) is untagged. A test fails if either check keeps the base's leading-parenthesis regex.
- [ ] `test_drive_loop.py`, scanner due: the first claude call's prompt is `/code-factory:manage <slug> discover` and every later call's is `drive once` (`drive once lean` under `--lean`, while the discover prompt has no `lean`); a `discovery: ok due=<scanner> ...` line with `session=`, `cost=`, and `total=` is logged before `pass 1:`. Not due: `discovery: not due` and no discover call.
- [ ] The discover session counts toward no pass budget or pass outcome: with `CODE_FACTORY_DRIVE_MAX` `1`, a discover session and pass 1 both run; a discover session that changes the graph followed by a pass 1 that changes nothing ends the loop after pass 1 with exit 0 and `changed=no` on it; a failed discover session followed by a failed pass 1 still retries pass 1 (pass 2 runs); its cost is in pass 1's `total=` and the loop total. A test fails if discovery is counted as a pass, in the fingerprint, or in `failed`.
- [ ] A discover session that leaves a cap marker logs `cap: discovery ended at context <tokens> (cap <cap>)` and the loop goes on to pass 1; followed by one unchanged cap pass, the loop does not log `stopped: two passes in a row hit the context cap`. A test fails if the discovery cap hit counts in `capped`.
- [ ] A discovery flock held by the test (another process holding `discovery-<fkey>.lock` with the factory dir's key) gives `discovery: skipped (...)`, no discover call, and the passes still run; a lock path that is a directory gives the `issue: discovery lock unusable (<path>); discovery skipped` line, no discover call, the passes run, and the directory still exists afterwards. A test fails if the key is taken from the project dir rather than the factory dir.
- [ ] The discover session's process holds no open descriptor on the discovery lock file (the stub inspects its own open files); a test fails if the loop's flock descriptor is inherited by the session.
- [ ] A `discovery.sh due` exit other than 0 and 1 logs `issue: discovery.sh due exited <rc>; discovery skipped`, makes no discover call, and the passes run.
- [ ] A `noplugin` discover session logs `stopped: discovery session failed (noplugin); answers are still waiting`, runs no pass, exits 1, leaves the rerun marker present, ends the log with `total cost:` and `ended`, prints the log path as stdout's last line, and does not re-exec for that marker. An `error` discover session logs `error=` on its `discovery:` line, sleeps no retry wait, and pass 1 runs.
- [ ] A live yield request present at start, with a scanner due, gives the `stopped before pass 1: ...` line, exit 0, and no claude call at all.
- [ ] A bot-style start (`--from-answer`, debounce 0) with a scanner due makes exactly one discover call and every later call is `drive once`; it logs no `skipped next.sh pick discover` line and exits 0. A second start of the same project while the test holds the loop flock makes no discover call: with `--from-answer` it exits 0 and queues a pass, and a plain start exits 1 (design question 7). A test fails if the pre-pass `next.sh` runs without `CODE_FACTORY_DRIVE_PASS=1`.
- [ ] `--lean` with no low-risk row and nothing that keeps a lean pass from draining logs `pass 1 not run: next.sh pick drained (...)`, exits 0, and starts no claude session for the passes; `LeanLoopTest`'s lean case asserts that in place of one unchanged pass. With an answered board item instead, pass 1 runs.
- [ ] Every other existing test in `tests/acceptance/test_drive_loop.py` and `tests/acceptance/test_next.py` keeps its assertions, and the implementer lists each test whose setup or expectation it edited.
- [ ] `commands/manage.md` (Mode `next` rule 4, Lean Picks, Mode `drive` table, Files cap checkpoint, Fresh-session loop), `pipelines/discovery.md`, and `docs/guide.md` state the loop-start discovery, the rule-4 skip in drive-loop sessions, the discover session's end at the cap, and the no-session `drained` pick per Scope items 3 to 5; review checks every statement in `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, and `README.md` of when discovery runs and when the loop starts no session agrees with the scripts.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the change.
- [ ] No INVARIANTS.md regressions

## Open questions

none
