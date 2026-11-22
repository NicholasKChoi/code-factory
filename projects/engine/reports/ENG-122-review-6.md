# ENG-122 review 6

- Branch: `eng-122-drive-pass-foreground-agents`, tip `cd22be8d415215c91c66d63e459b38d6a465b9fe`, base `origin/main`
- Mode: full review (first review of this branch)
- Verdict: **APPROVE**

## Blocking findings

None.

## Spec gaps

None.

## Stream-shape deviation (implementer finding) - checked

The ticket assumed completion arrives as `<task-notification>` text in a top-level user message. The
implementer found that a real `claude -p` stream carries it as a top-level
`{"type":"system","subtype":"task_notification","tool_use_id":...}` event instead. I checked this
myself with a scratch parser over `~/.local/state/code-factory/drive-81c9f98dadbd36f9.out`:
- That stream has 15 top-level `Agent` launches with `run_in_background: true` (`parent_tool_use_id: null`).
- Every completion is a system `task_notification` carrying the launch's `tool_use_id`.
- There is no top-level user-message `<task-notification>`.
- Subagents' own background shells also emit `task_started`/`task_notification` with ids that never
  match a top-level launch, so they cannot mark a launch done or count as one.

I extracted `unfinished_agents` from `scripts/drive-loop.sh` and ran it on that stream:
- The full stream with a `result` line appended printed `0`. All launches had completed; this review
  agent was launched in the foreground.
- The first 900 lines plus a `result` line printed
  `3 Implement ENG-122, Rework ENG-121, Review ENG-124`.
- Both outputs are correct.

How the check handles the deviation:
- It accepts both forms, matched by id (drive-loop.sh:197-202).
- It counts only top-level `Agent`/`Task` launches (drive-loop.sh:190-196).
- The test fakes both forms (`note`, `sys_note`).
- The ticket's Unverified assumptions field records the finding.

The handling is sound.

## Acceptance criteria

1. manage.md drive-pass rule (no background launch; parallel agents together in one message; "when no other agent is running" removed; no contradicting rule elsewhere) - **pass**.
   - manage.md:179-188.
   - I grepped `agents/ commands/ pipelines/ references/ README.md docs/guide.md` for background, foreground, "in parallel", "without waiting" and "as soon as".
   - The one contradiction, manage.md:954-956 (Batch gate "without waiting for other gates"), is qualified for drive passes.
   - The standalone.md:32 and docs.md:29 ticket-stage exception still agrees: manage.md:183-186 keeps it and adds the grouping.
   - milestone.md:86 (scanner "in the background") runs only in stage `project`, which manage.md:205 limits to `manage <new slug>`. It is not a drive pass.
   - common.md:123 refers to shell processes, not agents.
2. (respec 1) Ok pass with an unfinished background agent gets an `issue:` line and `changed=yes` - **pass**.
   - Code: drive-loop.sh:272-279.
   - Test: `UNFINISHED_CASES` row "background agent left running" asserts `changed_values == ["yes","no"]` and `issue_counts == [1]`.
   - Mutations M1 and M14 fail it.
3. Foreground-only launches, and a background launch completed before the result, get neither - **pass**.
   - Rows "foreground agents only" and both "completed by ..." rows.
   - M4 (flag every launch) fails the foreground row.
4. (respec 1) Id matching, and a repeated notification counted once - **pass**.
   - Rows "only the second of two launches completed" (assertIn a1, assertNotIn a2) and the two "repeated notification" rows.
   - M6 (completion by position) and M6b fail them.
5. (respec 1) A forced pick with an unfinished agent and no file moved gives no skipped-pick line, and the next pass runs - **pass**.
   - `test_unfinished_pass_with_forced_pick_is_not_a_skip`.
   - M3 (forced change after the skip branch) gives exit 1, and the test fails on it.
   - At base the test fails with `(1, 2, True)`.
6. (respec 1) Failure path unchanged - **pass**.
   - Code: `changed=yes` is forced only when `$result == ok` (drive-loop.sh:274), and the failure branch at :282-305 is untouched.
   - `test_failed_pass_keeps_its_path` compares exit code, pass count, `changed=` values, rerun marker and stop lines with and without the launch.
   - M2 fails it.
7. (respec 1) Pass cap still bounds the loop - **pass**.
   - Code: the check is inside the `for ((n = 1; n <= max ...` loop and adds no pass.
   - Test: `test_every_pass_unfinished_stops_at_the_cap` asserts exit 0, 3 passes and the cap line.
   - M15 fails it.
8. (respec 1) The count is a decimal number and the tests assert the count - **pass**. `issue_counts` parses the integer, and no wording is asserted.
9. Malformed lines and non-object JSON do not crash the check or change the status/cost summary - **pass**.
   - Code: try/except and an `isinstance` guard on each field.
   - Test: the `MALFORMED` row asserts `pass 1: ok` and `total=0.5`.
   - M11 fails it.
10. Pre-existing tests keep their assertions; lint and unit pass - **pass**.
    - The only change to existing tests is that `STUB` gains new step keys; existing steps print the same lines.
    - I ran `commands.lint`: rc 0, with shellcheck present at `/usr/bin/shellcheck`.
    - Unit: per the implementer's record (114 OK). I did not rerun it.
11. docs/guide.md describes the line, and no drive-pass doc statement is left untrue - **pass**.
    - guide.md:426-430 matches drive-loop.sh.
    - README.md has no launch statements.
12. No INVARIANTS.md regressions - **pass** (below).

Bug record: the implementer's report records that the new tests fail at base `bd0c6ed`, on the named assertions:
- `issue_counts [] != [1]`;
- the forced-pick tuple `(1, 2, True)`;
- the cap tuple.

These are the assertions that name the bug, not setup failures. The fix lands at the causes named in
the ticket's Context: the manage.md rule prose and the missing check in drive-loop.sh.

## Invariants touched

- **Rules agree across agents**: holds. See criterion 1.
- **Merging stays gated**: holds. The drive-loop.sh diff adds no `gh pr create`, `ready` or `merge`.
- **Plugin paths stay portable**: holds. No new path references.
- **State upgrades are never skipped**: not touched. There is no REPO.md field, state file format or
  layout change; the drive log gains a new line kind only.

## Checklist and conventions

- spec-checklist:
  - Names match Key surfaces (none changed).
  - Nothing out of scope is implemented: no subagent meta files, no relaunch inside the loop, shell waits untouched.
  - No invented constants. The 80-character description clip is display-only.
- REPO.md Every diff:
  - No REPO.md field change.
  - CHANGELOG entry present; I reread it against the whole diff and it is accurate.
  - No absolute plugin paths.
- REPO.md Scripts:
  - The usage header is updated (drive-loop.sh:23-26).
  - No new git command or destructive step.
  - No PATH or environment reliance.
- REPO.md Engine prompts:
  - The new rule is run by the manager in a drive pass.
  - It needs no input the pass lacks and no dialog.
- Conventions:
  - `unfinished_agents` mirrors `summarize` (drive-loop.sh:124-157): a heredoc Python function over the stream, the same try/except and `isinstance` guards, called through `read -r ... < <(...)`.
  - The log line follows the existing `printf '%s ...' "$(date +%H:%M)"` shape.
  - The tests follow the module's table plus `subTest` style (`CASES`, YieldTest's inline table) and reuse `DriveLoopTest.drive`.
- Hygiene: no ticket ids or factory pointers in the code, tests, commit message or docs.
- Doc claims: I checked each one in the implementer's list against the code, and found no others in the diff. All hold.
- Bot: REPO.md has no `reviewBot` block, so section 3 was skipped.
- UI inspection: not applicable (`commands.preview` is empty; no UI).

## Bot reconciliation

No review bot is configured.

## Non-blocking notes

- tests/acceptance/test_drive_loop.py:409-417 - test.
  - `test_unfinished_pass_with_forced_pick_is_not_a_skip` relies on the BACKLOG fixture making next.sh report `forced: yes` but never asserts it.
  - Without a forced pick the test passes whatever the loop does.
  - `ForcedPickTest` uses the identical fixture and fails loudly if it stops forcing, so the drift is caught today.
  - A direct assertion would make this test stand alone. For example, run `scripts/next.sh` on the scratch and assert `"forced: yes"` in its output before the drive.
- tests/acceptance/test_drive_loop.py:398-400 - convention. The module-level `passes_run` re-implements `YieldTest.passes_run` (test_drive_loop.py:315-321, which also handles a missing counter). `YieldTest.passes_run(s)` could be called the way the new tests call `DriveLoopTest.drive`. The same applies to the forced BACKLOG string, which duplicates `ForcedPickTest.run_loop`.
- drive-loop.sh:197-200: a top-level user message whose tool_result text quotes a `<task-notification>...<tool-use-id>X` block would mark X done. An example is a foreground agent's report or a `cat` of a transcript. This can only under-report, never force an extra pass. It is acceptable while the real stream uses the system event.
- Out of scope (also noted by the implementer):
  - manage.md:962 (Mode `drive`, "start babysitting ... without blocking on it") rests on a background `ci-wait.sh` shell wait (manage.md:1464-1468).
  - In a `drive once` pass that wait dies with the session.
  - The ticket excluded shell waits; it is a candidate backlog item.

## Coverage

- Files reviewed in full:
  - `scripts/drive-loop.sh` (whole file);
  - `tests/acceptance/test_drive_loop.py` (whole file);
  - the `commands/manage.md` diff and its surroundings (Files, run step 5, Mode drive, babysit);
  - the `docs/guide.md` diff;
  - `CHANGELOG.md`;
  - the `pipelines/standalone.md`, `pipelines/docs.md` and `pipelines/milestone.md` launch passages.
- Real-stream check: run on both kept streams in `~/.local/state/code-factory/` with a scratch parser and the extracted function.
- Not run, per the review role: the acceptance suite and `test_drive_loop.py`. Acceptance coverage was judged by reading the tests and the implementer's run, regression and mutation records.
- `commands.unit` was not rerun.
