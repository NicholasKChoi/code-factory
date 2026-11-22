# ENG-135: Run discovery at drive-loop start and start no session on a drained pick

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M3
- **Priority**: high
- **Risk**: high
- **Invariants**: Merging stays gated (`scripts/**` matches `scripts/drive-loop.sh`, `scripts/next.sh`, and `scripts/pass-context.sh`; the loop-start session runs `manage discover`, which opens, un-drafts, and merges nothing); Rules agree across agents (`commands/manage.md` Mode `next` rule 4, Lean, Mode `drive`, Files, and Fresh-session loop, `pipelines/discovery.md`, and `scripts/pass-context.sh`'s unit table must agree on who schedules discovery, on when the loop starts no session, and on which units have a cap checkpoint); Plugin paths stay portable (`commands/manage.md` and `pipelines/discovery.md` name plugin files only as `${CLAUDE_PLUGIN_ROOT}/...`); No owner answer is lost (adjacent, `bot/**` not touched: the lean `drained` conditions and the `noplugin` stop that touches the rerun marker exist so answered items are not skipped)
- **Unverified assumptions**: the Bash tool in a `claude -p` session inherits the session env, so the manager's in-session `next.sh` call sees `CODE_FACTORY_DRIVE_PASS=1` (already relied on by `lock.sh release` in drive passes; the tests run `next.sh` with the env set directly); a headless `claude -p "/code-factory:manage <slug> discover"` session runs Mode `discover` and its `init` event lists `code-factory:manage` in `slash_commands` as a `drive once` session does (the test stub fakes the session)
- **LOC estimate**: 150 (`scripts/drive-loop.sh` about 95: header comment, the discovery flock and due check, the discover session and its log lines, the noplugin stop, the `drained` branch beside `wait`, the pre-pass env prefix; `scripts/next.sh` about 25: header, rule 4 guard, lean `drained` conditions, one untagged-item rule; `scripts/pass-context.sh` about 3; `commands/manage.md` about 15; `pipelines/discovery.md` about 4; `docs/guide.md` about 8; tests and CHANGELOG excluded)
- **Depends on**: ENG-131, ENG-133
- **On merge**: none
- **Source**: MILESTONES.md M3.2, M3.4, and M3.3's no-double-run part; design/M3.md C4, Behavior rules "loop start", "loop-start discovery", "pass loop", "next.sh", and "discovery schedule" rows, Defaults; plan M3 outline C, design questions 6, 7, 8, 9 (proposed answers adopted); GitHub issue #132

## Context

Today `next.sh` rule 4 makes a due discovery scanner a forced `discover` pick ahead of ticket work, so in a drive loop a scan takes a whole pass and the bot's hourly trigger competes with delivery for the lock, and a `--lean` loop still starts a claude session on `pick: drained`. This ticket moves discovery in a drive loop to one `manage discover` session at loop start, under the manager lock and a repo-level discovery flock, makes `next.sh` skip rule 4 inside drive-loop sessions, and makes the loop start no session on `drained`, with `drained` printed only when nothing that a pass could act on (an answered board item, open PRs, an untagged backlog item with a free board slot) remains. Since a drive-loop pass then never runs `discover`, the context-cap checkpoint before a discovery scanner group is dropped (the loop-start session has no run log or Final summary for the cap stop to end through, and its scanners run as sub-agents), so the cap rule needs no exception for that session.

## Scope

Code read at `origin/main` `31547f6` (ENG-131 integrated: `scripts/pass-context.sh` and the manage.md Files "Context cap checkpoints" paragraph exist). `scripts/drive-loop.sh` and `commands/manage.md` Fresh-session loop as ENG-133 leaves them (its Scope): every claude session goes through `run_claude <prompt>`, which handles the cap marker before the session and sets `CODE_FACTORY_DRIVE_PASS=1`, `CODE_FACTORY_DRIVE_STREAM`, `CODE_FACTORY_DRIVE_CONTEXT_CAP`, and `ENABLE_CLAUDEAI_MCP_SERVERS=false` for that command; `summarize` gives the status, cost, `context=` peak, and the `init` extras; the pass loop reads the marker and logs the `cap:`, cap `issue:`, and extras `issue:` lines after each pass. This ticket does not edit `run_claude`.

1. **`scripts/next.sh`** (design C4):
   - New env input `CODE_FACTORY_DRIVE_PASS`. When it is exactly `1`, the pick form (plain and `lean`) does not run `discovery.sh due`, and rule 4 never matches; rules 1 to 3 and 5 onward, `report`, and `gaps` are unchanged. Unset or any other value keeps today's rule 4. The pick lines and exit codes are unchanged.
   - **Lean `drained`**: print `pick: drained`, `forced: no` only when none of these holds: an answered board item; `checkpoint.json` `openPRs` non-empty; an untagged BACKLOG.md item while `$B free` (`board.py ... free`) prints `none` or a number above 0. When one holds, print `pick: run`, `forced: no`, `why: lean: no low-risk work; pass for <...>`, the `<...>` naming each condition that holds (the answered `Q<n>` ids, open PRs, untagged backlog items); the existing lean deferral notes still follow. A missing `QUESTIONS.md` (`free` prints nothing) is no free slot (design question 8): a lean loop without a board leaves untagged items to a full pass.
   - **One untagged-item rule** for the lean `drained` test and the existing `wait` test (the `blocked` branch): a BACKLOG.md line starting `- ` on which the tag rule rules 3 and 5 use (`TAG`, a known tag anywhere on the line) finds no tag. Today's `wait` test uses a separate regex (`^- ` not followed by `(`), which counts `- see page (debug) blank` as untagged and `- (maybe) idea` as tagged; in a lean pass the first, deferred, would turn `drained` into a pass that can do nothing. For `wait` the change matters only for a bullet whose known tag is not leading, or a leading parenthesis that is not a known tag.
   - Header comment: the env input and what it skips, the new `drained` rule and the `run` form it prints instead, and the untagged-item rule.
2. **`scripts/drive-loop.sh`** (design Behavior rules "loop start", "loop-start discovery", "pass loop"):
   - **Order at start**: option parsing and cap validation, loop flock, manager lock, renewer, debounce (`--from-answer`), log and plugin args (all as today and in ENG-133), then a yield check, then loop-start discovery, then the pass loop. When `lock.sh yield-requested` reports a live request at the yield check, log the existing `stopped before pass 1: ...` line and end as today's pass-loop yield does (exit 0, no queued-answer restart) with no discovery.
   - **Discovery flock**: `discovery-<fkey>.lock` in the per-user state dir (`$state`, beside `drive-<key>.*`), `<fkey>` the first 16 hex digits of the SHA-1 of the factory dir's real path (the factory dir is the project dir's grandparent, as `fingerprint` already derives it; same derivation as `<key>`). Taken with a non-blocking `flock -n` on a descriptor the loop opens (not the loop flock's descriptor 9), held through the due check and the discover session, and released by closing it after the session's log lines and before pass 1 (on every path that leaves discovery: not due, a due error, ok, error, `noplugin`). The lock file is created when absent and reused when present (a flock leaves no stale state).
     - The discover session does not inherit that descriptor: the call site closes it for the `run_claude` call with a redirection on that call, so a process the session leaves running cannot hold the repo's discovery lock after the loop releases it, and `run_claude` itself stays as ENG-133 writes it.
     - Busy: log `discovery: skipped (another loop of this repo holds the discovery lock)` and go to the passes, with no due check.
     - The path cannot be opened or locked for another reason (a directory, a permission error): log `issue: discovery lock unusable (<path>); discovery skipped` and go to the passes. The path is left as it is. Telling busy from other `flock` failures is the implementer's choice (for example `flock -E`).
   - **Due check** under the flock: `bash "$plugin_root/scripts/discovery.sh" due "$factory"`. Exit 1: log `discovery: not due`. Exit 0: run the session below. Any other exit: log `issue: discovery.sh due exited <rc>; discovery skipped`, go to the passes. (At the base, a factory with no `REPO.md` makes `due` exit 2; an example of a way to reach this branch.)
   - **Discover session**: `phase "drive-loop discovery <scanners space-separated>"`, then `run_claude "/code-factory:manage <slug> discover"`, the same prompt in a `--lean` loop (`discover` takes no `lean`). It runs with the loop's exported `CODE_FACTORY_LOCK_OWNER` and `run_claude`'s `CODE_FACTORY_DRIVE_PASS=1`, so `discover` mode re-enters the loop's manager lock and its release leaves it in place; the loop itself never exports `CODE_FACTORY_DRIVE_PASS` (its own `lock.sh release` calls must release). After it, `summarize` and `add_cost` as for a pass, then log `discovery: <status> due=<scanners joined with ,> total=<shown> <summarize's session=... cost=... turns=... context=...[ error=...] | headline>` (design C2; `due=` from `discovery.sh due`'s stdout, one scanner per line, joined with `,`, design question 9). Then, with `discovery` in place of `pass <n>`: `issue: discovery loaded more than code-factory: plugins <names|none>; mcp <names|none>` when the `init` extras are non-empty, and `issue: discovery passed the context cap (<peak> >= <cap>) without stopping at a checkpoint` when the cap is on and the peak is at or above it. The loop does not read the cap marker after the discover session and logs no `cap:` line for it: after this ticket no checkpoint runs in a `discover` session (Scope item 3), and `run_claude` clears any marker before pass 1's session.
   - The discover session does not count toward `CODE_FACTORY_DRIVE_MAX`, `failed`, `limit_waits`, `skipped`, `capped`, or any pass's fingerprint (pass 1 takes its `before` fingerprint after discovery); its cost is in the loop total and in every later `total=`.
   - **Session outcomes**: `ok`: go to the passes. `error` (a CLI error, an error result, no result, or a usage limit): the `discovery:` line carries `error=`; no retry, no wait; go to the passes, where pass 1's usage-limit handling applies. `noplugin`: log `stopped: discovery session failed (noplugin); answers are still waiting`, touch `$rerun`, set status 1, run no pass, and leave through the normal end (the `total cost:` line, `ended`, the log path on stdout) with no `stopped at the <N>-pass cap` line, which skips the queued-answer restart because the status is non-zero (design question 6); the EXIT trap releases the manager lock.
   - **Pass loop**: the pre-pass call becomes `CODE_FACTORY_DRIVE_PASS=1 bash "$plugin_root/scripts/next.sh" ...`, the env set for that command only. A `pick: drained` (printed only by `next.sh lean`) is handled as `pick: wait` is today: log `pass <n> not run: next.sh pick drained (<why>)` and leave the loop with status 0 and the queued-answer restart check; no session starts.
   - A due scanner that comes due mid-loop is not run in this loop; the next loop start, including the queued-answer `exec` re-start, checks again.
   - Header comment: loop-start discovery (order, the flock, its path, and that the session does not inherit it, the line forms, the noplugin stop, that it does not count as a pass), the `drained` skip beside `wait`, and the pre-pass env. Replace the sentence about `pick: wait` rather than adding a second one.
3. **No cap checkpoint in a `discover` session** (decided by the owner: drop it):
   - `commands/manage.md` Files, "Context cap checkpoints": the "a discovery scanner group" unit and its `pass-context.sh check discovery` call go. The paragraph's exit-3 rule (end through the Final summary order with **context cap**), Run log's "a context cap stop (`cap:`, Files)", and Mode `drive` Terminal conditions **Context cap** then hold for every session that reaches a checkpoint, with no exception; they are not edited.
   - `scripts/pass-context.sh`: the `discovery` unit goes from the header's unit table, the usage line, and the accepted-unit check, so `check discovery` exits 2 with usage like any name not in the table.
4. **`commands/manage.md`**, other sections:
   - Mode `next` step 2, the `discovery.sh due` rule: in a drive-loop session (`CODE_FACTORY_DRIVE_PASS=1`) `next.sh` skips it, because `drive-loop.sh` runs due scanners at its start; elsewhere (interactive `next`, single-session `drive`) it stands.
   - **Lean**, Picks bullet: `pick: drained` is printed where the plain form prints `continue` only when no answered board item, no open PR, and no untagged backlog item with a free slot remains; otherwise the pick is `run`, so reconcile, answer routing, and triage still run. `drive-loop.sh --lean` starts no session on `drained`.
   - Mode `drive` table, the `discover` row: a `drive-loop.sh` pass never picks it (the loop runs due scanners at its start); single-session `drive` and `drive once` outside the loop still do.
   - Fresh-session loop: statements made incomplete: what the loop does before its first pass (it now runs due discovery scanners once, in one `manage discover` session under the manager lock and the repo's discovery lock, skipped when another loop of the repo holds that lock; passes never pick `discover`), and when it starts no session (it states none today; `pick: wait`, and `pick: drained` in a `--lean` loop, end the loop with no session).
   - Every other statement in `commands/`, `agents/`, `pipelines/`, `references/` of when `discover` is picked, when the loop starts no session, or which units have a cap checkpoint agrees (the search at `31547f6` found only the statements above, `pipelines/discovery.md`, and `scripts/pass-context.sh`; Mode `report`'s "whether it is due (`discovery.sh due`)" stays true).
5. **`pipelines/discovery.md`**: Mode `discover`'s "`next` picks it when `$D due` exits 0" becomes untrue in a drive loop (the loop start runs it; rule 4 picks it elsewhere). Step 3's "the next pass retries" a failed scanner becomes untrue in a drive loop (the next loop start does). The watermark sentence naming "the bot's hourly check" stays for ENG-136.
6. **`docs/guide.md`**:
   - Flow table: the `LOOP` row's scripts gain `discovery.sh`; the `NEXT` row's "`next.sh`, which runs `discovery.sh due`" becomes untrue in a drive-loop session.
   - Flow diagram: no edge shows the loop running discovery itself; add one from `LOOP` to `DISC` at loop start. The `CRON` node stays for ENG-136.
   - Discovery paragraph: "`next` runs the due ones first" becomes untrue for a drive loop (it runs them at its start, once). The hourly-check sentence stays for ENG-136.
   - Drive-loop paragraph (ENG-133 owns its plugin and cap sentences): "When `scripts/next.sh` prints `pick: wait` ... starts no claude session" gains `drained` for a `--lean` loop and loop-start discovery; the Lean paragraph's "A lean drive ends as drained when nothing a lean pass can do remains" becomes incomplete (drained now needs no answered item, open PR, or untagged item with a free slot, and the loop starts no session on it).
7. **Tests**:
   - `tests/acceptance/test_next.py`: new rows for the env and the lean `drained` conditions (criteria below). Existing tests: the search found `test_due_discovery_forces_discover` (runs with no env, as the fixture strips `CODE_FACTORY_DRIVE_PASS`) and the lean tests that expect `drained` with no board, no `openPRs`, and only leading-tag or no backlog bullets; each keeps its assertions.
   - `tests/acceptance/test_drive_loop.py`: the stub (with ENG-133's argv and env recording, extended to `CODE_FACTORY_LOCK_OWNER`) tells a discover call from a pass by its prompt and can try the discovery flock itself; new cases per the criteria. Existing tests: `DriveLoopTest.drive` turns every scanner off, so every existing case now logs `discovery: not due` and makes no discover call; the search found no test that pins the whole log, a line count, or a line index. `LeanLoopTest.test_lean_loop_stops_after_one_unchanged_pass` asserts one lean pass on a `drained` pick, the behavior this ticket changes: it gets the new expectation (no pass, the `not run ... drained` line, no session). Every other test keeps its assertions; one that the change makes depend on a setting keeps that setting in its setup.
   - `tests/acceptance/test_pass_context.py`: a test of the changed unit table takes the new table (`discovery` is now a rejected name, for example moved from `UNITS` to `REJECTED`); `PromptCallTest.test_every_prompt_call_is_one_the_script_accepts` keeps its assertions. Every other test keeps its assertions.
8. **`CHANGELOG.md`** `## Unreleased`: one entry.

No new prompt call to a script: the discover session makes the calls a drive pass that picks `discover` makes today, minus the removed checkpoint, under the same base allow group; the loop's own `discovery.sh` and `next.sh` calls run outside claude permissions.

Overlap with tickets in flight (rebase onto whichever merges first):
- ENG-133 (dependency, `needs_spec`): `scripts/drive-loop.sh` (`run_claude`, `summarize`, the after-session lines this ticket reuses for discovery), `tests/acceptance/test_drive_loop.py` stub, manage.md Fresh-session loop, the `docs/guide.md` drive-loop paragraph. Its Out of scope names a `cap:` line with `discovery` as this ticket's; after this ticket there is none.
- ENG-134 (`spec_ready`): parses the `discovery:` line in the design C2 form, which this ticket writes unchanged; `docs/guide.md`.
- ENG-136 (`spec_ready`, depends on this ticket): the guide's `CRON` node and hourly sentence and `pipelines/discovery.md`'s watermark sentence, which this ticket leaves.
- ENG-128, ENG-129, ENG-130 (`tested`): `commands/manage.md` and `docs/guide.md` at other sections, `CHANGELOG.md`.

**Out of scope:** removing `bot/run.py` `discovery_loop` and its tests, the guide's `CRON` node and hourly sentence, and the watermark sentence in `pipelines/discovery.md` (ENG-136); `run_claude`, the cap marker mechanics, and `summarize`'s fields (ENG-133); the pass checkpoint rule for every other unit (ENG-131); the discovery flock for interactive `manage discover` (design Defaults: not taken there); discovery in single-session `drive` (rule 4 stays); running a scanner that comes due mid-loop; `scripts/control.py` (it counts only `pass <n>: ` lines, and reads a `stopped:` line as the outcome as it does today); a migration (no `REPO.md` field, state file format, or state dir layout changes; the discovery lock is a new file in the per-user state dir, outside the factory state dir).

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
    D -->|"exit 0: scanners"| RC["run_claude: manage slug discover (lock owner, DRIVE_PASS=1, flock fd closed for the call; no cap checkpoint inside)"]
  end
  subgraph record
    RC --> DL["discovery: status due=a,b total= ...; extras and peak issue: lines with discovery; no cap: line"]
    DL -->|noplugin| STOP["stopped: discovery session failed (noplugin); touch rerun; release flock; exit 1 via normal end"]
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
- [ ] (respec 1) The discover call's recorded env has `CODE_FACTORY_DRIVE_PASS=1` and a `CODE_FACTORY_LOCK_OWNER` equal to the pass call's. The project's manager lock is free after the loop ends (as `assert_lock_free` checks) in each of: a loop that ran an ok discover session and passes, the `noplugin` discovery stop, and the busy-discovery-flock path. A test fails if the loop exports `CODE_FACTORY_DRIVE_PASS` (its own release then leaves the manager lock held) or the session runs under another lock owner.
- [ ] (respec 1) The discovery flock is held exactly across the discover session: the discover call's stub, opening `discovery-<fkey>.lock` afresh, cannot take a non-blocking flock on it, and the pass-1 call's stub can; after the loop ends the lock is free. A test fails if the loop releases the flock before the session, or keeps it held into the passes.
- [ ] The discover session counts toward no pass budget or pass outcome: with `CODE_FACTORY_DRIVE_MAX` `1`, a discover session and pass 1 both run; a discover session that changes the graph followed by a pass 1 that changes nothing ends the loop after pass 1 with exit 0 and `changed=no` on it; a failed discover session followed by a failed pass 1 still retries pass 1 (pass 2 runs); its cost is in pass 1's `total=` and the loop total. A test fails if discovery is counted as a pass, in the fingerprint, or in `failed`.
- [ ] (respec 1) A discover session that leaves a cap marker logs no `cap:` line, and a pass 1 that leaves none logs no `cap:` line and its `changed=` follows the fingerprint (an unchanged pass 1 ends the loop with exit 0). A discover session whose top-level peak is at or above the cap logs `issue: discovery passed the context cap (<peak> >= <cap>) without stopping at a checkpoint`, and one whose `init` lists a foreign plugin logs `issue: discovery loaded more than code-factory: ...`; the loop goes on to pass 1 in each case. A test fails if the discover session's marker is read, or counts as pass 1's cap hit.
- [ ] (respec 1) `pass-context.sh check discovery` exits 2 with a usage message and no stdout, under every env the rejected-name test uses, and every other unit still reaches the cap check; `PromptCallTest` keeps its assertion, so a prompt that still calls `check discovery` fails it. `commands/manage.md` Files lists no discovery scanner group checkpoint.
- [ ] A discovery flock held by the test (another process holding `discovery-<fkey>.lock` with the factory dir's key) gives `discovery: skipped (...)`, no discover call, and the passes still run; a lock path that is a directory gives the `issue: discovery lock unusable (<path>); discovery skipped` line, no discover call, the passes run, and the directory still exists afterwards. A test fails if the key is taken from the project dir rather than the factory dir.
- [ ] The discover session's process holds no open descriptor on the discovery lock file (the stub inspects its own open files); a test fails if the loop's flock descriptor is inherited by the session.
- [ ] A `discovery.sh due` exit other than 0 and 1 logs `issue: discovery.sh due exited <rc>; discovery skipped`, makes no discover call, and the passes run.
- [ ] (respec 1) A `noplugin` discover session logs `stopped: discovery session failed (noplugin); answers are still waiting`, runs no pass, exits 1, leaves the rerun marker present, ends the log with `total cost:` and `ended` and no `stopped at the` pass-cap line, prints the log path as stdout's last line, and does not re-exec for that marker. An `error` discover session logs `error=` on its `discovery:` line, sleeps no retry wait, and pass 1 runs.
- [ ] A live yield request present at start, with a scanner due, gives the `stopped before pass 1: ...` line, exit 0, and no claude call at all.
- [ ] A bot-style start (`--from-answer`, debounce 0) with a scanner due makes exactly one discover call and every later call is `drive once`; it logs no `skipped next.sh pick discover` line and exits 0. A second start of the same project while the test holds the loop flock makes no discover call: with `--from-answer` it exits 0 and queues a pass, and a plain start exits 1 (design question 7). A test fails if the pre-pass `next.sh` runs without `CODE_FACTORY_DRIVE_PASS=1`.
- [ ] `--lean` with no low-risk row and nothing that keeps a lean pass from draining logs `pass 1 not run: next.sh pick drained (...)`, exits 0, and starts no claude session for the passes; `LeanLoopTest`'s lean case asserts that in place of one unchanged pass. With an answered board item instead, pass 1 runs.
- [ ] (respec 1) Every other existing test in `tests/acceptance/test_drive_loop.py`, `tests/acceptance/test_next.py`, and `tests/acceptance/test_pass_context.py` keeps its assertions, and the implementer lists each test whose setup or expectation it edited.
- [ ] (respec 1) `commands/manage.md` (Mode `next` rule 4, Lean Picks, Mode `drive` table, Files cap checkpoints, Fresh-session loop), `pipelines/discovery.md`, and `docs/guide.md` state the loop-start discovery, the rule-4 skip in drive-loop sessions, and the no-session `drained` pick per Scope items 3 to 6; review checks every statement in `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, and `README.md` of when discovery runs, when the loop starts no session, and which units have a cap checkpoint agrees with the scripts.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the change.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-22

- Underspecified: the discover-session cap rule was a prose exception to the Files cap rule with no test and three unedited statements of that rule; the discovery flock's hold window and the session's lock owner and env had no failing test; "No owner answer is lost" was not named; Scope was read at a stale base.
- Changed: the discovery scanner group checkpoint and the `pass-context.sh` `discovery` unit go (design rows put to the owner), so the loop logs no discovery `cap:` line; new criteria pin the flock window, the session's env, the manager lock release on three paths, and no pass-cap line after a `noplugin` stop; the descriptor is closed at the call site, leaving `run_claude` to ENG-133; Scope re-read at `31547f6`.
- No branch work exists yet.

## Re-spec 2 - 2026-11-22

- Underspecified: the owner had not confirmed dropping the discovery scanner group cap checkpoint.
- Changed: the owner confirmed the drop; Scope item 3 stands as decided and the Open questions entry is removed.
- Existing branch work: none exists yet.

## Rework 1 - 2026-11-22 (review, text)

Review tip bd353df: delta mode after the fix. Findings:

- `docs/guide.md:448-450` (text): the Lean drained sentence omits two conditions that make `next.sh lean` pick `run` or `discover`.

Required fixes:

- [x] In `docs/guide.md`, replace the sentence from "A lean drive ends as drained" through "(manage.md, Lean)." with exactly: "A lean drive ends as drained, starting no session, when nothing a lean pass can do remains: no low-risk work, no `(standalone bug)`, `(standalone chore)`, or `(docs)` item in BACKLOG.md, no due discovery scanner (outside a drive loop), no answered board item, no open PR, and no untagged backlog item while the board has a free slot (manage.md, Lean)."
