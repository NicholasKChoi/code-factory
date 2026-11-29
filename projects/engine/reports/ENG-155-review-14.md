# ENG-155 review 14

- Branch `eng-155-manage-driver-handoff-and-guide`, tip b1932baa0c95c30fca2cda673f9a0dd27d4a8ff6, base origin/main (7992c24, which is still the merge base). This is Rework 1 after review 12 bounced tip 0fc8d6f. I was the gate that bounced it, and the bounce was not text-only, so this is a full review.
- Delta since 0fc8d6f: one line, `tests/acceptance/test_driver_handoff.py:133` `self.assertFalse(os.path.exists(self.path))`. No other file changed, so every claim checked in review 12 still applies to the same bytes. I re-read these in full at the tip: scripts/driver-handoff.py, tests/acceptance/test_driver_handoff.py, and the manage.md Driver handoff section.
- Implementer reports read: ENG-155-implementer-5.md, -11.md, and -13.md.
- Scratch: `worktrees/review-eng-155-manage-driver-handoff-and-guide`, removed after this report.

## Blocking findings

None.

## Acceptance criteria

1. pass - `ListTest`: the all-kinds test (out of key order, with a blank line), 13 malformed rows each placed between two valid lines with exact stdout and exit 3, and the no-file test.
2. pass - `test_lines_the_driver_writes_are_valid`, six subtests.
3. pass - :112-133. Removal keeps order; the h10 line survives `done h1` (whole key matched); removing the last line deletes the file; an absent key leaves the file byte-identical with exit 1; no file gives exit 1 and the file stays absent. The :133 assertion is the review 12 fix, and implementer-13 recorded it failing at :133 under the `open(path, "a").close()` break at driver-handoff.py:200.
4. pass - `test_rerun_of_a_retired_key_is_a_no_op`.
5. pass - `test_failed_rewrite_exits_4_and_keeps_the_file`.
6. pass - `UsageTest`, 8 rows.
7. pass - allow.sh, init.md, and upgrade.md are unchanged since review 12, which verified them.
8. pass - `test_two_spaces_in_the_why_are_kept_but_not_before_it`. The header matches `problem`.
9. pass - manage.md Driver handoff, re-read at the tip.
10. pass - `test_state_line_relaunches_only_an_in_progress_row`, `test_return_and_error_lines_route_by_kind`.
11. pass - `test_ci_and_auto_merge_route_only_a_live_pr`: 5 cases for each of the two kinds.
12. pass - `test_exits`, 10 rows. The `route()` helper checks all three files are byte-identical.
13. pass - manage.md: the `gh pr view` step, how `route` output and exits are acted on, and the `ci` CI wait re-run.
14. pass - manage.md: `done` timing per kind, and the paragraph saying that ordering stays prose.
15. pass - `test_removes_a_later_malformed_line_reusing_the_key`, plus the header sentence.
16. pass - manage.md Rework in place and templates/ticket.md (unchanged since review 12).
17. pass - unchanged since review 12.
18. pass - unchanged since review 12. `route` is read-only, and the diff adds no new PR open, ready, or merge path.

## Invariants touched

- Rules agree across agents: holds.
- Merging stays gated: holds.
- Plugin paths stay portable: holds.
- State upgrades are never skipped: holds. No REPO.md field or state format change.

## Mutation record check

I ran `mutation-items.sh` against origin/main. It printed 66 items.

- The new :133 assertion has implementer-13's row, failing at :133.
- :132 has a fresh row in implementer-13, failing at :132.
- Every other item is in implementer-11's table at its old line number. Items after :132 shift by +1, as implementer-13 states; I checked that the test text at each shifted line matches.
- scripts/driver-handoff.py is unchanged since those breaks were recorded, so the break lines still hold.
- No item is missing a row, has an empty row, or fails at another item's line.

## Lint

`commands.lint` ran through run.sh with shellcheck present: exit 0, no output.

## Bot reconciliation

Did not run: REPO.md has no `reviewBot` block.

## UI inspection

Did not run: `commands.preview` is empty and the diff changes no browser UI.

## Non-blocking notes

- Carried from review 12: the manage.md ordering of Driver handoff against Checkouts `checkout.sh clean`; the `state` relaunch wording (docs for a Docs ticket, inferring rework context); a blank-only handoff file stalls the driver; a drive `run` pick reaches Driver handoff twice; `open_prs` is read before the status check.
- `scripts/driver-handoff.py:206-209`: `tempfile.mkstemp` creates the file mode 0600, so after a `done` rewrite the handoff file loses its original mode. Every reader is the same user, so there is no impact today.

## Coverage

- Reviewed at the tip:
  - scripts/driver-handoff.py, in full
  - tests/acceptance/test_driver_handoff.py, in full
  - commands/manage.md Driver handoff
- The other diff files (init.md, upgrade.md, allow.sh, guide.md, templates/ticket.md, the other manage.md hunks) are byte-identical to 0fc8d6f, which review 12 reviewed in full against run-pass.py, graph.sh, and the cited manage.md sections.
- REPO.md review checklist: I applied Every diff, Engine prompts, and Scripts. Bot and Hook do not apply.
- Not run: acceptance and unit tests. I judged them by reading and from the implementer records. LSP was not available.

## Verdict
verdict: APPROVE
tip: b1932baa0c95c30fca2cda673f9a0dd27d4a8ff6
