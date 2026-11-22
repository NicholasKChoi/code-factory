# ENG-122 implementer report 5

- Ticket: ENG-122 (Bug, high risk), first pass (no Rework sections; Re-spec 1 noted no branch).
- Branch: `eng-122-drive-pass-foreground-agents`, base `origin/main` (bd0c6ed).
- Tip: `cd22be8d415215c91c66d63e459b38d6a465b9fe`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-122-drive-pass-foreground-agents` (created fresh by `checkout.sh task`, so the own-commit check was skipped)

## Files touched

- `scripts/drive-loop.sh`: new `unfinished_agents` stream check after `summarize`; in the pass loop, reads it, forces `changed=yes` on an ok pass before the pass line and the skip branch, and logs an `issue:` line; header comment gains the unfinished-agent rerun.
- `tests/acceptance/test_drive_loop.py`: stub gains `agents` / `after_result` step keys (background, foreground, and subagent launches; user-message and system notifications; raw lines); new `UnfinishedAgentTest` with 4 tests.
- `commands/manage.md`: rewrote the drive-pass launch paragraph (Files); the `run` Batch gate step's "without waiting for other gates" now says that in a drive pass the gate launches with the next foreground group.
- `docs/guide.md`: drive-loop paragraph describes the unfinished-agent `issue:` line and rerun.
- `CHANGELOG.md`: one Unreleased entry.
- Ticket (state dir): appended the confirmed stream shape to Unverified assumptions.

## Stream shape confirmed (Unverified assumptions)

I checked `~/.local/state/code-factory/drive-81c9f98dadbd36f9.out`. This is the live stream of the pass that launched this agent: 9 top-level background `Agent` launches. I made a copy and appended a `result` line so the check had an end event.
- Launch: matches the ticket. It is `type: assistant`, `parent_tool_use_id: null`, with a `tool_use` block where `name: "Agent"`, `input.run_in_background: true` and `input.description` is set.
- Completion: **differs from the ticket's assumption.** It appeared as a top-level system event `{"type":"system","subtype":"task_notification","tool_use_id":...,"status":"completed",...}`. No top-level user message carrying `<task-notification>` text appeared in this stream. That text form is what session transcripts hold (`~/.claude/projects/.../*.jsonl`: `<task-notification><task-id>..</task-id><tool-use-id>toolu_..</tool-use-id><status>completed</status>...`).
- The stream also carries subagents' own messages, with `parent_tool_use_id` set to the call that launched them. It also carries `task_notification` events for background shell commands.
- What the check does:
  - It accepts both completion forms and matches each by id.
  - It counts only top-level (`parent_tool_use_id` null) `Agent`/`Task` launches with `run_in_background: true`.
  - It reads notification text only from top-level user messages. A subagent's tool output that quotes `<tool-use-id>` text is ignored.
- Run on the copy, the check printed `3 Implement ENG-122, Implement ENG-124, Review ENG-121`, the agents still running at that point. It printed `0` on the other kept stream (a pass with no launches).
- Both forms are faked in the test (`note` = user-message text, `sys_note` = system event). This is recorded in the ticket's Unverified assumptions field.

## Tests

- `python3 -m unittest test_drive_loop` (from `tests/acceptance`, under `timeout 500`): 14 tests OK (10 existing, unchanged assertions; 4 new).
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 114 run, OK, 37 skipped (discord.py absent locally).
- `commands.lint`: rc 0, shellcheck present (`/usr/bin/shellcheck`), no findings.
- `codegen`, `build`: not set.

The acceptance spec file `tests/acceptance/test_drive_loop.py` was edited. I ran it alone with the command above (`acceptanceSetup` is empty). I never ran the whole `commands.acceptance` suite.

Invariants the new tests encode:
- `test_unfinished_background_agents` (table `UNFINISHED_CASES`, 10 rows):
  - An unfinished background launch gets an `issue:` line with the count and a forced `changed=yes`.
  - Foreground-only launches get neither.
  - A launch completed (user-message or system form) gets neither.
  - Matching is by id, not position.
  - A repeated notification counts once.
  - A notification after the result does not count.
  - Subagent launches are ignored.
  - Malformed lines and non-object JSON neither crash the check nor change pass 1's `ok` status and `total=0.5`.
- `test_unfinished_pass_with_forced_pick_is_not_a_skip`: with a forced pick, two unfinished passes and `CODE_FACTORY_DRIVE_MAX=2` end with exit 0 after 2 passes and no skipped-pick line.
- `test_every_pass_unfinished_stops_at_the_cap`: `MAX=3`, every pass unfinished: exit 0, 3 passes, counts `[1,1,1]`, cap line.
- `test_failed_pass_keeps_its_path` (4 rows): the same failing steps with and without an unfinished launch give the same exit code, pass count, `changed=` values, rerun marker, and stop lines. An error-result pass logs the `issue:` line; a pass with no result logs none.

## Bug regression at base

- Scratch `regress-ENG-122` at base `bd0c6ed51e0991c2f3a25c894a18b0a2c4cf19ea`. I copied the new test file in and ran `timeout 500 python3 -m unittest test_drive_loop.UnfinishedAgentTest`: FAILED (failures=9). The scratch was removed afterwards.
- Failed assertions at base:
  - `issue_counts(lines)`, `[] != [1]`: rows "background agent left running", "only the second of two launches completed", "repeated notification for the first of two launches", "notification after the result event", "malformed lines beside an unfinished launch".
  - The forced-pick tuple, `(1, 2, True) != (0, 2, False)`: at base the loop stopped with exit 1 after a skipped pick.
  - The cap tuple, `(0, 1, [], False) != (0, 3, [1,1,1], True)`.
  - Failure-path `issue_counts`, `[] != [1]` and `[] != [1, 1]`.
- The rows that expect no line pass at base by design. They are control rows that catch over-reporting.

## Mutation checks

A script (`/tmp/claude/eng122/mutate.py`) applied one break at a time to `scripts/drive-loop.sh` and ran the named test. It restored the file in a `finally` block; the run printed `restored: True`. Line numbers are at tip.

| Break (`scripts/drive-loop.sh`) | Failed (row / assertion) |
|---|---|
| M1: drop `[[ $unfinished != 0 && $result == ok ]] && changed=yes` (l.274) | detection rows with a count, at `changed_values`; forced-pick tuple; cap tuple |
| M2: drop `&& $result == ok` (l.274) | failure rows "two error results in a row" and "error result then an ok pass", at `outcomes[0] == outcomes[1]` |
| M3: move forced change after the skip branch | forced-pick tuple (exit 1, skipped line) |
| M4: drop the `run_in_background is True` filter (l.195) | "foreground agents only", at `issue_counts` |
| M5: drop `if i not in done` (l.204) | both completed-single rows, "only the second...", both repeated rows, at `issue_counts` |
| M6: completion by position, `list(launched.values())[len(done):]` (l.204) | "only the second of two launches completed", at `assertIn(launch, issue)` |
| M6b: `done.update` → `symmetric_difference_update` (l.200) | "repeated notification for one completed launch" and "...for the first of two launches", at `issue_counts` |
| M7: ignore user-message notifications (l.200) | "completed by a user-message notification" (and the rows that complete through it), at `issue_counts` |
| M8: ignore system `task_notification` (l.202) | "completed by a system task_notification", at `issue_counts` |
| M9: read completions to end of stream instead of the result | "notification after the result event", at `issue_counts` |
| M10: drop the `parent_tool_use_id is None` filter (l.190) | "background launch by a subagent", at `issue_counts` |
| M11: drop the non-object guard in `unfinished_agents` (l.186) | "malformed lines beside an unfinished launch", at `issue_counts` |
| M12: check the stream even with no result event | failure rows "no result then an ok pass" and "two passes without a result", at `issue_counts` |
| M13a: drop descriptions from the output | all count rows, at `assertIn(launch, issue)` |
| M13b: describe all launches, not the unfinished ones | "only the second..." and "repeated...first of two", at `assertNotIn(launch, issue)` |
| M14: never print the `issue:` line (l.276) | detection count rows; cap tuple; failure error rows, at `issue_counts` |
| M15: unfinished pass not counted toward the cap (`n=$((n-1))`) | cap tuple |
| M16: `status=1` on an unfinished pass | detection count rows, at `assertEqual(code, 0)` |
| M17: check output read into `shown` (clobbers the pass total) | no-line rows, at the `" pass 1: ok " ... " total=0.5 "` assertion |

Coverage:
- Every detection row and every failure row has a break that fails that row's own check.
- Every assertion in the new tests failed under at least one break.
- Two runs initially hit setup errors rather than assertion failures: dropping `summarize`'s guard crashed the loop before the assertion ran, and `exit 3` printed no log path. I replaced them with M17 and M16 (`status=1`), which fail on the assertions.
- An M13a variant (`"" or`) did not break anything. I fixed it to `"" and` and reran it.

No break was committed: the file was restored and `git status` was clean before the commit.

## Pre-existing tests edited

None. The existing `STUB` gained new step keys only; existing steps print the same lines.

## Doc claims

- `scripts/drive-loop.sh` header: "A pass whose stream shows an agent launched in the background with no completion notification by its result event gets an `issue:` line in the log; when the pass succeeded it also counts as a pass that changed something, so the next pass runs at once (within the pass cap)."
  - Backed by: `unfinished_agents`, loop lines 272-279, and the `for ((n = 1; n <= max ...` cap.
- `unfinished_agents` comment: "Prints "<count> <descriptions>" ... count is how many agents the manager launched in the background whose completion notification had not arrived by the last result event, matched to the launch by tool_use_id; descriptions are their launch descriptions, comma-separated. A stream without a result event prints 0."
  - Backed by: the `top` filter, `launched`/`done`, `at_result` overwritten at each result, and `print(0)` when `at_result` is None or empty.
- Loop comment: "Before the skip branch below, so a killed agent's pass is rerun rather than counted as skipped."
  - Backed by: the line order relative to `if [[ $changed == no && $forced == yes ]]`. "Killed" is the ticket's Context fact about `claude -p`.
- `commands/manage.md` (Files): "`claude -p` ends the session when the pass ends its turn, and kills an agent still running in the background about 10 minutes later, losing its work."
  - Backed by: ticket Context (not code).
- `commands/manage.md` (Files), the rule sentences:
  - "in a drive pass no agent is launched in the background: launch every agent in the foreground, and launch agents that may run in parallel together in one message, which returns when all of them have returned."
  - "A gate or task that becomes ready while such a group runs waits for the next group."
  - "The ticket stage is the exception ... each group holding the items that order lets start at that point."
  - "Never end the pass's turn while an agent is still running."
  - These are prompt rules taken from the ticket's Scope.
- `commands/manage.md` (Files): "`drive-loop.sh` logs an `issue:` line for a pass that ends with a background agent unfinished and, when that pass succeeded, runs the next pass at once."
  - Backed by: `drive-loop.sh` loop lines 272-279.
- `commands/manage.md` `run` step 5: "(in a drive pass, with the next foreground group, per the drive pass launch rule in Files)". Prompt rule.
- `docs/guide.md`: "A pass runs its agents in the foreground; a pass that still ends with an agent running in the background (which `claude -p` kills about 10 minutes after the pass ends) gets an `issue:` line with the unfinished count and the agents' descriptions, and when the pass otherwise succeeded the loop runs the next pass at once, within its pass cap."
  - Backed by: `drive-loop.sh` and the manage.md rule.
- `CHANGELOG.md` entry: rereading it against the whole diff, every clause matches. These are the manage.md rule, the id-matched check up to the result event, the `issue:` line with count and descriptions, the ok pass treated as changed before the forced-pick skip, the unchanged failure path, and the cap.

## Invariant check

- Rules agree across agents: upheld.
  - Grepped `commands/`, `pipelines/`, `agents/`, `references/`, `README.md` and `docs/guide.md` for `background`, `foreground`, `in parallel` and "without waiting".
  - The `pipelines/standalone.md` and `pipelines/docs.md` ticket-stage exception still agrees: it is still the exception to launching parallel agents together, and the same-file order now forms the groups.
  - The one contradiction I found was `commands/manage.md` `run` step 5, "Launch it as soon as such a batch exists, without waiting for other gates of the pass to return". I narrowed it for drive passes.
  - `pipelines/milestone.md` step 5 (first-milestone discovery scanner "in the background") runs only in the `project` stage for a new slug, which manage.md says runs only for a new slug (interactive `manage <new slug>`). I left it, as Scope directs.
  - `lock.sh --wait` (manage.md:115) and `ci-wait.sh` (babysit) are shell waits, not agents. Left unchanged.
- Merging stays gated: upheld. The `drive-loop.sh` change adds no `gh pr create`, `ready` or `merge`.
- Plugin paths stay portable: no new path references other than bare file mentions, matching the surrounding prose.
- State upgrades: no `REPO.md` field, state file format or layout change. `drive-*.md` gains a new line kind only.

## Out-of-scope findings

- `commands/manage.md` Mode `drive` says "start babysitting ... for each batch that opens or updates PRs, without blocking on it". Babysit waits through a `ci-wait.sh` shell in the background (manage.md:1468). In a `drive once` pass, that wait ends with the session when the turn ends. Same class as this bug, but for a shell wait. Scope left shell waits alone.
- The live drive pass that launched this agent (stream `drive-81c9f98dadbd36f9.out`) launched 9 agents in the background. This is the bug in progress.

## Status

`needs_review`
