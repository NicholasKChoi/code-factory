# ENG-009 review 2

Verdict: APPROVE
Branch: eng-009-drive-log-cost-totals, tip 33d756d906109ce6b055277e79aa4e1bdbe7c83b, base main (118c181). Full review of `git diff main...HEAD`, with the Rework 1 fix checked against review 1.

## Blocking findings

None.

Rework 1 required fixes:
- One `CASES` table walked with `subTest`: **landed**. Its columns are name, steps, env, exit code, stop line, per-pass totals, and final total (test_drive_loop.py:37-60 and 106-116). I diffed `51aa6af..HEAD`: all six rows keep their steps and expected values exactly, including the bool, null, absent, and string costs, the no-result pass, 0.1+0.2 -> `0.3`, and 0.0123.
- A fresh `Scratch()` per row, registered with `addCleanup` and passed into `drive()`: **landed** (lines 109-111 and 64). This matches the sibling `LayoutTest.make` (test_fixture.py:55-57).
- Acceptance run recorded: implementer-2 recorded 28 tests OK, plus a sum-reset mutation that failed two rows.

## Spec gaps

None blocking. See note 1.

## Acceptance criteria

1. Running total per pass, and the second line is the sum: **pass**. drive-loop.sh:179 adds the cost and line 182 prints `total=$shown`. The test rows expect `["0.1","0.3","0.3"]`, `["0.25","0.25","0.75"]`, and `["0.1","0.3"]`. A per-pass reset fails all of these.
2. The log ends with the loop total, including retried failed passes: **pass**. Line 217 runs on the only path that writes `ended`. In the failed-pass stop row, the retry is the second failed pass and it adds up to 0.75. `final_total` requires the total on the line directly before the single `ended` line.
3. A no-result, null, or absent cost adds nothing, and the loop behaves as before: **pass**. summarize maps any non-finite or non-number cost to `-` (line 131), and add_cost skips `-` (line 147). The no-result row retries and exits 0. The null and absent rows keep the total at 0.5. A crash would drop `ended` and fail `final_total`.
4. The total is rounded to at most 4 decimals: **pass**. Line 149 uses `quantize(0.0001)` and then strips trailing zeros. The `0.3` row and the `0.0123` row each fail under 2-decimal rounding or with no rounding.
5. A boolean cost adds nothing: **pass**. Line 131 excludes `bool`, and the `{"cost": True}` row fails (it would show 1.5) if that exclusion is removed.
6. Loop control is unchanged: **pass**. By reading: the only changes are the extra `read`, the `total=` field, and the `total cost:` line. The cap, fingerprint, retry, limit-wait, lock, rerun, and exit code logic are byte-identical. The test rows assert exit 1 plus the stop line for the failed path, and exit 0 plus the cap line for the cap path.
7. Acceptance case with a stub `CLAUDE_BIN`: **pass**. The stub answers `plugin list` and its init record names `code-factory:manage`. Changed passes append to TASK-GRAPH.md, and `RETRY_WAIT=0` and `DEBOUNCE=0` are set. A dropped or reset sum fails the totals assertions.
8. All three docs name the total: **pass**. These are the usage header (drive-loop.sh:12-14), manage.md:677, and guide.md:307. None of them says the log records per-pass cost only.
9. Lint and unit pass, and pre-existing tests are unchanged: **pass**. I ran `commands.lint` (OK) and `commands.unit` (67 OK, 18 skipped) at 33d756d. The only test file in the diff is the new one.
10. No invariant regressions, and no `gh` call: **pass**. There is no `gh` in the diff.

Invariants touched:
- Rules agree across agents: **holds**. manage.md:677 and guide.md:307 match the script. Nothing parses the log, and the loop's stdout (`echo "$log"`) is unchanged.
- Merging stays gated: **holds**. The diff adds no `gh` call.
- State upgrades: not touched. The drive log is a report, not state.

spec-checklist: the contracts, scope, and naming items hold. The out-of-scope items (dollar cap, per-agent breakdown, persisted totals, `bot/`) are absent. The engine items for commands/manage.md (rule agreement, no new gh pr call) hold. The other items' paths are not touched.

Doc claims checked against the code:
- summarize header (lines 103-104): its output shape and its `-` rule match lines 130-136.
- add_cost header (140-141): it prints the exact sum and then the 4-decimal rounding, which matches 146-150.
- Usage header, CHANGELOG, manage.md, and guide.md: see AC 8 and note 2.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this step was skipped.

## Non-blocking notes

1. The ticket Type is Chore, but the change is visible to the owner: the log gains totals. Taken literally, the Chore rule makes this NEEDS_SPEC ("it is not a Chore"). I kept it a note, as review 1 did. The ticket explicitly mandates the change, and re-spec 1 confirmed the type. The acceptance case exists and the implementer ran it, so the gap this rule protects against (acceptance-test does not run) is covered. **The manager should retype tickets like this one as Feature in future.**
2. The usage header and CHANGELOG say the log "ends with the loop total", but the literal last line is `ended`. This uses the ticket's own AC 2 wording, and the Scope allows the total "before or with `ended`". It is not contradicted.
3. drive-loop.sh:131-136: the per-pass `cost=` field now prints `-` where it used to print raw values such as `None`. This was disclosed and is harmless.
4. drive-loop.sh:149: a cost of 1e24 or more would make `quantize` raise. add_cost would then print nothing, `read` would fail, and `set -e` would end the loop. This is unrealistic for a USD pass cost, so it is not a finding.
5. A pre-existing issue, already noted in review 1, still stands. drive-loop.sh:69-72: `kill "$renewer"` leaves its `sleep 20` child running. Each of the six test rows leaves one sleep behind for at most 20 s, and the test's comment at lines 82-83 states this accurately. It belongs in BACKLOG.
6. `final_total` uses bare `assert` (lines 101 and 103), which `python -O` strips. The suite does not run under -O, and the `assertEqual` that follows would still catch a missing total.

## Coverage

- Reviewed: scripts/drive-loop.sh (the whole file, every exit path), tests/acceptance/test_drive_loop.py (each row against the Bar and the mutations above), the sibling tests test_fixture.py and test_locate.py and fixture.py, commands/manage.md, docs/guide.md, CHANGELOG.md, and both commit messages (no ticket ids or PR numbers).
- REPO.md Review checklist: I applied Every diff (no REPO.md field changed, no migration needed, CHANGELOG entry present) and Scripts (the usage header matches the unchanged argument parsing and exit codes, there are no new git commands, and add_cost uses `python3` from PATH exactly as summarize does). Engine prompts: the manage.md edit is one descriptive clause and adds no new step.
- LESSONS.md has no entries.
- No UI changed and `commands.preview` is empty, so there was no UI inspection.
- I ran no acceptance tests. I judged acceptance coverage by reading the tests.
- LSP was not available.
