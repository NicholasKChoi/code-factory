# Tech-lead gate: batch ENG-207-ENG-207

## Decision

No blockers and no untested hotspots. I pushed the branch and opened a draft PR.

- https://github.com/NicholasKChoi/code-factory/pull/286: base `main`, new, head `fdac7c57b32241802495ba9da628047be0984fb8`

### Merge risk
**medium** - changes the on-disk name of a taken drive request, a format every bot process reads; reads stay backward-compatible with pid-only names, but code from before this change skips (logs and leaves) a new-form leftover, so a revert while one exists leaves it unrecovered

### Review focus
- [`bot/run.py:253-267`](https://github.com/NicholasKChoi/code-factory/pull/286/files#diff-e116a9529b3c2ba96294bdd8198e505ef23fbe6e156a2f595429e685366b727cR253-R267) - if a live taker were misread as dead, a second bot would claim the same request and start a second drive - check that only a readable identity that differs makes a running pid dead, and that an unreadable one keeps the leftover live - pinned by [`tests/acceptance/test_take_request.py`: test_a_leftover_of_a_reused_pid_is_recovered_and_one_of_the_same_process_is_left_alone](https://github.com/NicholasKChoi/code-factory/pull/286/files#diff-8ccc030f7cec105f15d3a40341d53cbddfe59f987887bfb294d596299e9f8955R335-R346) and [`bot/tests/test_discord.py`: test_an_unreadable_identity_or_a_pid_only_name_keeps_a_running_pids_leftover](https://github.com/NicholasKChoi/code-factory/pull/286/files#diff-dbec36c51eca7d919b73818481b5839976edbe3a5bc14624ce79be6ab286980dR1213-R1224)
- [`bot/run.py:215-226`](https://github.com/NicholasKChoi/code-factory/pull/286/files#diff-e116a9529b3c2ba96294bdd8198e505ef23fbe6e156a2f595429e685366b727cR215-R226) - if the `/proc` parse picked the wrong field, two different processes could read as having the same identity, and the reused-pid leftover would wait again - check that the start time is taken from the 20th field after the last `)`, since a command name can contain spaces and `)` - pinned by [`tests/acceptance/test_take_request.py`: test_the_real_identity_lookup_tells_processes_apart_on_each_source](https://github.com/NicholasKChoi/code-factory/pull/286/files#diff-8ccc030f7cec105f15d3a40341d53cbddfe59f987887bfb294d596299e9f8955R293-R306)

How the hotspot tests pin these ranges:
- The identity comparison is pinned twice. The acceptance case (real bot, nothing patched) asserts that exactly one drive starts and the same-identity file stays. The unit case asserts that the unreadable-identity and pid-only leftovers stay while the reused one is recovered.
- The `/proc` parse is pinned by the odd-name case (comm `a b) c`). If the parse split at the first `)`, `fields[19]` would land on itrealvalue, which is 0 for both processes, so `assertNotEqual(ids[2], ids[5])` would fail.

## Reviewed

- Commit range: `dfb625c0..fdac7c57`, 5 commits.
- Files: `bot/run.py` (+73/-17), `bot/tests/test_discord.py` (+116/-3), `tests/acceptance/test_take_request.py` (+87/-2).
- Checks run:
  - Invariants: "No owner answer is lost" is kept, because every uncertain read counts as live. The other three invariants cover paths this diff does not touch.
  - Open questions: none in the project or the ticket.
  - The ticket's scope rules and the stack check pass: single standalone task, and its diff against `main` holds only its own commits.
  - No ticket `Source` names a GitHub issue, so the PR body has no Fixes or Refs line.

## Non-blocking notes

- **Pid namespaces (no producer):** a bot in another pid namespace sees pids that mean different processes, and now marks such a leftover dead when the pid is held by a process with a different identity. A double start would need two live bots serving one project at once, and `scripts/question-bot.sh` holds `bot.lock` across pid namespaces, so nothing produces that case. It also improves recovery of a leftover left by a sandboxed bot that died.
- **Taken name after reboot (not a regression):** Linux start time is counted in ticks since boot. After a reboot, a new process could match a pre-reboot leftover's pid and start tick, and would then be treated as the live taker. That was already the behavior when the pid alone was running.
- **`ps` blocks the event loop on non-Linux:** `ps_start` runs synchronously in the async loop, for up to `PS_TIMEOUT`=5 s per call. It is normally milliseconds. On Linux it is a file read.
- **macOS/BSD `ps` source has no test there:** it appears in the PR as a Preview check, taken from the ticket's Unverified assumptions.
- **CI is the first run of the new unit cases:** the `RequestLoopTest` cases skip locally without discord.py (suite report).

## Verdict
verdict: OPENED
pr: ENG-207 286 fdac7c57b32241802495ba9da628047be0984fb8 new
