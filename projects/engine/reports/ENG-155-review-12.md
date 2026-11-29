# ENG-155 review 12

- Branch `eng-155-manage-driver-handoff-and-guide`, tip 0fc8d6f322ec3adb8a7e3c2c8591267a9aaa4bfb, base origin/main (7992c24). Full review after the Re-spec 4 rework, risk high. Implementer reports read: ENG-155-implementer-5.md and ENG-155-implementer-11.md.
- Scratch: `worktrees/review-eng-155-manage-driver-handoff-and-guide`, removed after this report.

## Blocking findings

1. `tests/acceptance/test_driver_handoff.py:130-132` - test - Criterion 3 asks that "an absent key, or no file, exits 1 and leaves the file byte-identical". For the no-file case the test now checks only the exit code. The rework deleted the `assertFalse(os.path.exists(self.path))` after this `done`, and implementer-11 says it was deleted because the state "already held before the call". That reasoning is wrong. The assertion can fail: implementer-5's record has a break ("done no-file creates an empty file", :105) that failed it at the old test:119. As the test stands, a `done` that creates an empty `reports/driver-handoff.md` when none exists passes. That defect is material. run-pass.py's prescan exits 10 whenever the file exists. `list` on an empty file prints nothing and exits 0, so no `done` ever runs and the file is never deleted. `status` shows nothing either. Every later driver pass would fall back to a session with nothing to route, and no item would reach Needs you. Direction: after line 132, add `self.assertFalse(os.path.exists(self.path))`.
   - Production change it fails on: `scripts/driver-handoff.py:199-200`, `cmd_done`'s `text is None` branch. Make it create the file (`open(path, "a").close()`) before `return 1`.
   - Precondition: line 130 removed the file, so it is absent before the call.
   - Before the call the file is absent. Afterwards it is absent under the correct code and present (0 bytes) under the break.
   - Record that break and its failing line in the implementer report's Mutation checks.

## Acceptance criteria

1. pass - `ListTest.test_one_valid_line_of_each_kind_prints_in_file_order` covers all five kinds out of key order, plus a blank line. `test_malformed_lines_exit_3_and_valid_lines_still_print` has 13 rows. Each malformed line sits between two valid lines, and the test asserts the exact stdout and exit 3. `test_no_file_exits_1_with_no_output` covers the missing file.
2. pass - `test_lines_the_driver_writes_are_valid` has six subtests. I checked their forms against run-pass.py `add_handoff` and its call sites (:513, :793, :812, :1241, :1246, :1343).
3. fail - The removal, order, h10-survives (whole key), last-line-deletes, and absent-key byte-identical checks all hold. The no-file case no longer checks that the file stays absent (finding 1).
4. pass - `test_rerun_of_a_retired_key_is_a_no_op`.
5. pass - `test_failed_rewrite_exits_4_and_keeps_the_file` patches `os.replace` in-process. It asserts exit 4, the content unchanged, and no temp file left.
6. pass - `UsageTest` has 8 rows over list, done, and route, asserting exit 2 and empty stdout.
7. pass - `allow.sh:79` writes the rule. init.md:178 and upgrade.md:38 and :47 name `driver-handoff.py`, and upgrade.md:67-69 states the cost. The diff only adds names, so every script named before is still named. Implementer-11 ran `test_allow_coverage` and it passed. Implementer-5 recorded it failing on the new calls with the rule removed.
8. pass - `test_two_spaces_in_the_why_are_kept_but_not_before_it` covers inside, at the start, and before the why. The header (driver-handoff.py:20-22) matches `problem` (:79-80).
9. pass - manage.md:265-366 states:
   - when it runs;
   - what each `list` and `done` exit and a denied call do;
   - the routing of all five kinds, with a batch line routed once;
   - the two driver-made exceptions for `return` (suite spec-gap, batch tech-lead);
   - an `error` line as the rerun already made;
   - the deletion landing in the state commit.
10. pass - `test_state_line_relaunches_only_an_in_progress_row` checks in_progress -> `relaunch: h3 ENG-3`, and ready, rework, and tested -> `retire:`. `test_return_and_error_lines_route_by_kind` checks `route:` for return and error.
11. pass - `test_ci_and_auto_merge_route_only_a_live_pr` runs the five cases for both kinds. Each non-live case changes exactly one check away from live, and "no entry" has another PR's entry (99) present.
12. pass - `test_exits` has 10 rows (exit 1 x3, exit 2 x5, exit 4 x2) with empty stdout. The `route()` helper (:193-197) asserts all three files are byte-identical after every call.
13. pass - manage.md:291-322:
   - `gh pr view <n> --repo <host>/<repo> --json state` runs first, and a failed call keeps the line;
   - `retire:` retires first with no routing;
   - `relaunch:` relaunches on the recorded branch and retires the line after that return is routed;
   - each `route` exit and a denied call have a stated action;
   - the checks are left to the script;
   - a `ci` line re-runs the CI wait.
   A grep finds no Open-PR-pass recovery claim.
14. pass - manage.md:337-362 gives the `done` timing per kind and says this ordering stays prose, bounded by `route` and `done` idempotence.
15. pass - `test_removes_a_later_malformed_line_reusing_the_key`. Header :49-50.
16. pass - manage.md:935-941 and templates/ticket.md:84-87.
17. pass - manage.md:1201-1202, :1339, :1371-1382, and :1902-1905; guide.md:72-73, :142, and :452-503. A grep of guide.md, manage.md, and README.md finds no unconditional "every drive-loop pass is a `drive once` session" statement.
18. pass - A grep of agents/, pipelines/, and references/ for `driver-handoff|Driver handoff` finds no other statement of the routing. `route` is read-only. `auto-merge` routes only to Batch gate step 5, so the diff adds no open, ready, or merge path. New calls use `${CLAUDE_PLUGIN_ROOT}/scripts/...`.

## Invariants touched

- Rules agree across agents: holds. manage.md is the only router. upgrade.md, init.md, allow.sh, and guide.md agree with it and with the script header. See the note on `checkout.sh clean` ordering below.
- Merging stays gated: holds. The diff adds no gh pr create, ready, or merge call. `route` only prints.
- Plugin paths stay portable: holds (manage.md, templates/ticket.md).
- State upgrades are never skipped: holds. No REPO.md field or state file format changes. The ticket.md comment describes a section form no existing ticket holds.

## Mutation record check

I ran `mutation-items.sh` on the task checkout against origin/main. It printed 64 items, and I checked each against implementer-11's table, with implementer-5's still standing for unchanged list and done items.

- Every item has a row that fails at its own `file:line`.
- Some rows fail inside the item's own helper: :196 via :208; :201 from :212 and :241; :266 for the exit rows.
- The break line numbers match the file at the tip.
- I found no missing, empty, or foreign-line rows.

The only gap is that finding 1's restored assertion will need its own row.

## Lint

`commands.lint` ran through run.sh with shellcheck present: exit 0, no output.

## Bot reconciliation

Did not run: REPO.md has no `reviewBot` block.

## UI inspection

Did not run: `commands.preview` is empty and the diff changes no browser UI.

## Non-blocking notes

- manage.md:271-273 against :875-876. Driver handoff runs "right after the mode opens its run log ... and before any other mode work". Checkouts says `checkout.sh clean` runs "at the start of `run`, `drive`, and `babysit`, under the lock and before any agent launches". Handoff routing launches agents: the implementer relaunch, the babysitter, and the agents return routing starts. So a literal reader cannot satisfy both orderings. No concrete harm results. Every agent the handoff launches has returned before the next step, and `clean` keeps live task checkouts. Naming the order would remove the ambiguity, for example "after the Checkouts `clean` step". This wording comes from ticket Scope 3.
- manage.md:316-320, the `state` relaunch. Two things could be clearer:
  - "launch the implementer as Gate order does" should say "(docs for a Docs ticket)", because `prepare_impl` sets `in_progress` before a `docs` launch too (run-pass.py:953, :984).
  - The row no longer says whether it was `ready` or `rework`, so the relaunch has to infer the rework context from the ticket's last Rework section. The text does not say so.
- The note from review 6 still stands: a handoff file with only blank lines makes `list` exit 0 with nothing printed, so the file never goes away and the driver exits 10 forever. Only a hand edit makes one. It is the same stall as finding 1, from another cause.
- The note from review 6 still stands: a drive pass whose pick is `run` reaches Driver handoff twice, once before the pick and once at Mode `run`'s start (manage.md:1134).
- `driver-handoff.py:185`: `open_prs` is read before the status check, so an unreadable checkpoint.json gives exit 4 even for a row that already moved off `in_review`. That fails closed and matches the header. No change needed.

## Coverage

- Reviewed in full:
  - scripts/driver-handoff.py
  - tests/acceptance/test_driver_handoff.py
  - scripts/allow.sh
  - commands/init.md and commands/upgrade.md (the diff hunks)
  - commands/manage.md: the Driver handoff section and the other diff hunks, plus the sections they cite (Plugin script calls / Denied call, Run log, Gate order, Checkouts, Mode `run`, Mode `drive` and Handoffs, Fresh-session loop)
  - templates/ticket.md
  - docs/guide.md
- Claims checked against:
  - scripts/run-pass.py: header, `add_handoff` call sites, `prepare_impl`, `on_tech_lead`, `record_pr`
  - scripts/graph.sh `get`
  - scripts/drive-cost.py header
- REPO.md review checklist: I applied the Every diff, Engine prompts, and Scripts sections. Bot and Hook do not apply.
- Not run: acceptance and unit tests, judged by reading them and from the implementer's record. LSP was not available.

## Required fixes

- [ ] tests/acceptance/test_driver_handoff.py:132 - After `self.assertEqual(done.returncode, 1)`, add `self.assertFalse(os.path.exists(self.path))`, so the no-file `done` case checks that the file stays absent, as criterion 3 requires. Mutation-check it with `scripts/driver-handoff.py:200` changed to create the file (`open(path, "a").close()`) before `return 1`, and record that row in the implementer report.

## Verdict
verdict: REQUEST_CHANGES
tip: 0fc8d6f322ec3adb8a7e3c2c8591267a9aaa4bfb
text-only: no
