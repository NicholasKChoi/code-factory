# ENG-009 review 1

Verdict: REQUEST CHANGES
Branch: eng-009-drive-log-cost-totals, tip 51aa6afcd16170640d4f28c95392797be7ea60b3, base main (118c181). Full review.

## Blocking findings

1. tests/acceptance/test_drive_loop.py:79-111 - convention - Four test blocks repeat the same body and differ only in input and expected values: `test_running_total_sums_passes_and_float_sum_is_rounded`, `test_sub_cent_cost_is_not_shown_as_zero`, `test_passes_without_numeric_cost_add_nothing`, and `test_retried_failed_pass_counts_and_no_result_pass_does_not_break_the_sum`. Each one is `drive(steps)`, then `assertEqual(code, 0)`, then `assertEqual(pass_totals(lines), [...])`, then `assertEqual(final_total(lines), ...)`. The two stop tests (lines 113-130) have the same shape plus one stop-line assertion and an expected exit code. - why it matters: common.md Tests requires cases that differ only in input and expected value to be rows in one table. The review Bar makes three or more such blocks a blocking convention finding. - direction: Replace the blocks with one module-level table, for example `CASES = [(name, steps, env, code, stop_line_or_None, pass_totals, final_total), ...]`, and one test method that loops `with self.subTest(name):`. Give each row a fresh `Scratch()` registered with `self.addCleanup(s.cleanup)`, and pass that scratch to `drive()` as a parameter. A shared scratch would not work, because the log name `drive-%Y%m%d-%H%M.md` is minute-grained (rows would append to one log) and the stub counter file would carry over between rows. When `stop_line` is set, assert it is present. Keep every current row and expected value unchanged, including the boolean, null, absent, string, and no-result passes and the 0.1+0.2 and 0.0123 cases. Each row must still fail under the same mutations the implementer recorded: resetting the total per pass, removing the `bool` exclusion, rounding to 0.01, and dropping the `total cost:` line.

## Spec gaps

None blocking. See note 1 on the ticket Type.

## Acceptance criteria

1. Running total per pass line, second pass is the sum: **pass**. drive-loop.sh:178-182 prints `total=$shown` after `add_cost`. Test rows expect `["0.1", "0.3", "0.3"]` and `["0.25", "0.75"]`.
2. Log ends with the loop total, which includes retried failed passes: **pass**. drive-loop.sh:217 runs on the only path that writes `ended`. `test_failed_pass_stop_logs_total_and_exits_1` sums two failed passes (the second is the retry) to 0.75, and `final_total` checks that the line sits right before `ended`.
3. A no-result, null, or absent cost adds nothing and loop behavior is unchanged: **pass**. summarize maps these to `-` (line 131) and add_cost skips `-` (line 147). In the tests, a no-result pass is retried and the loop exits 0, and null and absent costs keep the total at 0.5. A crash would drop the `ended` line, and `final_total` would then fail.
4. Rounding to at most 4 decimals, `0.3` and sub-cent: **pass**. `quantize(0.0001)` then strip (line 149). Tests cover `0.3` and `0.0123`. I also checked by hand: 1e-07 shows `0`, 0.00015 shows `0.0002`, 100 shows `100`, and scientific-notation reprs round-trip through `Decimal`.
5. A boolean cost adds nothing: **pass**. `isinstance(cost, bool)` is excluded at line 131, and the test row `{"cost": True}` keeps the total at 0.5.
6. Loop control unchanged: **pass**. By reading: only the per-pass printf gains `total=` and one `total cost:` line is added before `ended`. The pass cap, fingerprint, retry, limit-wait, lock, rerun exec, and exit codes are untouched. The tests assert exit 1 on a failed stop and exit 0 with the cap line. Per the ticket, the limit-wait path is not tested.
7. Acceptance case with a stub `CLAUDE_BIN`: **pass**. The stub answers `plugin list` and emits an init record with `code-factory:manage`. Changed passes append to TASK-GRAPH.md, and `RETRY_WAIT=0` and `DEBOUNCE=0` are set. Dropping or resetting the sum fails the totals assertions. The layout is a blocking finding (above).
8. Three docs say the log includes the total: **pass**. The usage header (lines 12-14), manage.md:677, and guide.md:307 each say so, and none claims per-pass cost only.
9. Lint and unit pass, and pre-existing tests are unchanged: **pass**. I ran `commands.lint` (OK) and `commands.unit` (67 OK, 18 skipped). The diff's only test change is the new file `tests/acceptance/test_drive_loop.py`.
10. No invariant regressions and no `gh` call: **pass**.

Invariants touched:
- Rules agree across agents: **holds**. I grepped agents/, commands/, pipelines/, references/, docs/, scripts/, bot/, and hooks/. The only statements about the drive log are manage.md:677 and guide.md:307, and both agree with the script. Nothing parses the log: bot/run.py only reads the loop's stdout into drive-loop.log, and the stdout output (`echo "$log"`) is unchanged.
- Merging stays gated: **holds**. The diff adds no `gh` calls.
- State upgrades: not touched. The drive log is a report, not a state file format, so no migration is needed.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this step was skipped.

## Non-blocking notes

1. Ticket Type is Chore, but the change is owner-visible: the log gains a total. The Chore rule says no owner-visible change. The ticket mandates this change, re-spec 1 confirmed the Chore type, and an acceptance case was written anyway, so I did not raise this as NEEDS_SPEC. Future tickets like this should be typed Feature, so that acceptance-test runs.
2. drive-loop.sh:131-136: the per-pass `cost=` field now shows `-` for a non-numeric cost (it used to show the raw value, such as `None`). This is owner-visible, the implementer disclosed it, it is harmless, and it is not named in the ticket.
3. The usage header and CHANGELOG say "the log ends with the loop total". The literal last line is `HH:MM ended`, with the total on the line before it. The ticket allows the total "before or with `ended`", so I read this as accurate enough. A stricter wording would be "the log closes with the loop total before `ended`".
4. The implementer's out-of-scope finding is confirmed by reading drive-loop.sh:69-72. `kill "$renewer"` kills the subshell but not its `sleep 20` child, which keeps inherited stdout/stderr open for up to 20 s. A caller that reads the loop's output through a pipe blocks until it exits. This is pre-existing; it belongs in BACKLOG.
5. manage.md:677 is now about 150 characters long. manage.md already has 120 lines over 100 characters, so this is not a convention departure.

## Coverage

- Reviewed: scripts/drive-loop.sh (the whole file, every exit path), tests/acceptance/test_drive_loop.py, tests/acceptance/fixture.py (env isolation: XDG_STATE_HOME and TMPDIR are scoped to the scratch, so the lock and stream files stay inside it), commands/manage.md, docs/guide.md, CHANGELOG.md, and the commit message (no ticket ids).
- REPO.md Review checklist: I applied Every diff (no REPO.md field changed, no migration needed, CHANGELOG entry present) and Scripts (the usage header matches the unchanged argument parsing; no new git commands; add_cost depends on PATH exactly as summarize already did).
- No UI was changed, and `commands.preview` is empty, so there was no UI inspection.
- Per the review rules, I did not run any acceptance tests; I judged acceptance coverage by reading the tests.
- LSP was not available.
