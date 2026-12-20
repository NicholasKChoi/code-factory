# ENG-254 implementer report 5

- Ticket: ENG-254 (risk standard), Re-spec 1 scope, first branch work
- Branch: eng-254-rework-py-append, base origin/main (3ddccee5)
- Tip: 78bb6cee54f1807b104aac5a408cdb98516ee16c
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-254-rework-py-append

## Files touched

- `scripts/rework.py` (new): `append` CLI and importable function; the moved `rework_sections`, `latest_rework`, `criteria_items`, `apply_criteria` and the `SOURCE`, `REWORK_HEAD`, `CRIT_ITEM` patterns; typed errors (`UsageError` 2, `NotBounce` 3, `NoFixes` 3, `CriterionError` 2 with `.criterion`, `LintError` 4 with `.n` and `.output`, `SetError` 2); header states the contract, exit codes, and module seam.
- `scripts/run-pass.py`: deleted the moved helpers and patterns and `GATE_ORDER`; loads rework.py by path (`_load_rework`); `Pass.bounce` keeps the no-fixes, `reworkCap` and `respecThreshold` handoffs then calls `rework.append` with `write=` and `set_row=` callables over `Pass.write_ticket` and `Pass.set_row(rid, gate=gate, ...)`, mapping `CriterionError` and `LintError` to the same handoff reasons; `bounce` lost its now-unused `passed_none` and `bounced` parameters (the suite caller no longer passes them); header "Driver-written Rework" paragraph points to rework.py's header.
- `commands/manage.md`: Rework in place: step 1's count, copy, `criterion:`, and bookkeeping rules for review, acceptance-test, and suite bounces replaced by one `rework.py append` call with its exit table (0, 2, 3, 4); the hand-written path for gates without a report, Text-only and Rebase kinds, step 3, and the "cut a new ticket" rule stay; the "A Rework section the pass driver wrote" paragraph is now a pointer that keeps the `Source:` delta-base meaning stated once.
- `tests/acceptance/test_rework.py` (new): 16 cases on `ScratchCase`, script run as a subprocess.
- `tests/acceptance/test_run_pass.py`: two new cases in `FakePluginCase` (`test_bounce_sets_row_once`, `test_no_required_fixes_hands_off_before_the_cap`) plus `import types`. No existing assertion changed.

## Departures worth a look

- `append` takes a third optional callable, `warn(line)`, beyond the two the ticket names (write, set_row). Without it the driver would log lint warnings after the `set <id> rework` run-log line, where today they come before it; `warn=self.log` keeps the order. The result also carries the warnings (the CLI prints them).
- The "no Required fixes" case in `test_run_pass.py` calls `Pass.bounce` directly with a fake verdict object: no report `verdict.parse` accepts can reach it (REQUEST_CHANGES, IMPL_DEFECT and a suite FAIL's `### <id>` group each need an item), so a driver run cannot produce it.
- A fenced `## Rework` heading cannot sit in a ticket that `ticket-lint.py` accepts (lint does not skip fences), so `test_n_counts_headings_outside_fences_not_reworkcount` runs rework.py from a copy of `scripts/` whose `ticket-lint.py` is a stub that passes. Other cases that need a lint stub (warnings) do the same.
- The report's `tip:`/`sha:` fallback to the row's `branchTip` is kept as moved, but is unreachable through `verdict.parse` (both keys are required for the bounce words), so no test covers it.

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p test_rework.py`: 16 tests, OK (at tip).
- `test_run_pass.py` full file at the pre-test-addition commit: 112 tests OK; the two new cases and the changed assertions run OK individually; `test_r*.py` (test_rework, test_run_pass, and the other test_r* files) ran 221 tests OK one commit before the tip, which only added two heading assertions to test_rework.py (16 tests, OK at the tip).
- Lint stage (`commands.lint` parts plus `bash -n`, `py_compile`, `test_allow_coverage.py` 19 OK, `test_load_budget.py` 4 OK, `migration-check.sh`) and `commands.unit` (`bot/tests`: 160 run, 63 skipped for missing discord.py, OK): pass. shellcheck is not installed locally (skipped by the lint command, per REPO.md Tooling gaps).
- Codegen and build are unset in REPO.md.
- Invariants encoded: N counts fenced-aware headings, never `reworkCount`; section format and Source line; passed tips carried, own gate dropped, voided by a Re-spec, suite none; suite copies only its group; `criterion:` replace in place and insert before the anchor, past-list leaves bytes unchanged; `--text` leaves `reworkCount` alone and must agree with the report; unparsed report exit 2, non-bounce word or missing fixes exit 3, lint failure exit 4 with the section kept and the row unchanged; one `graph.sh set` and one `set <id> rework` log line per driver bounce; "no Required fixes" is handed off before the cap.

No acceptance spec file in the harness-change sense was added: `test_rework.py` is the ticket's named test file and was run as a single file (`python3 -m unittest discover -s tests/acceptance -p test_rework.py`, `commands.acceptanceSetup` unset); mutation-checked below.

## Pre-existing tests edited

None. `tests/acceptance/test_run_pass.py` gained two cases and an import only.

## Doc claims

- `scripts/run-pass.py` header: "Driver-written Rework: scripts/rework.py `append` writes the section (its header states the format and the order of its checks); the driver passes its own ticket write and row set." True: `Pass.bounce` calls `rework.append(..., write=, set_row=)`; rework.py header states both.
- `scripts/rework.py` header claims, each against code: exit codes in `main` and the error classes' `.code`; "a failed `graph.sh set`" is exit 2 with the section left (`SetError`, `_graph_set`); "There is no flag for a (rebase) Rework" (argparse accepts only `--text`; `test_flag_must_agree_with_report[--rebase]`); "Checks, all before anything is written": ticket and row read, flags, `_checked_report`, fixes, `apply_criteria` all run before `write`; the lint and row set come after.
- `commands/manage.md` Rework in place: "Exit 0: it printed `rework <id> <N> <reworkCount>`" (`main`); "Exit 2 (usage, an unparsed report, a flag that disagrees with the report, a `criterion:` past the list): nothing is written" (`UsageError`, `CriterionError` raise before `write`); "Exit 3 (the report's word is not the gate's bounce word, or it has no Required fixes)" (`NotBounce`, `NoFixes`); "Exit 4 (lint errors, on stderr): the section is in the ticket and the row is unchanged" (`LintError` after `write`, before set, `test_lint_error_keeps_section_and_row`). Not claimed there: a failed `graph.sh set`, which is exit 2 with the section kept (it falls under "fix the call" in the prose only loosely; the header states it).

## Pinned outputs

None pinned from an engine.

## Mutation checks

`at 78bb6cee54f1807b104aac5a408cdb98516ee16c 5176b731b5c0a09f`

Breaks ran in the `mutate-254` scratch (`checkout.sh scratch ... mutate-254 eng-254-rework-py-append eng-254-rework-py-append`), the changed test files copied in and committed there, no dependency install needed (stdlib only, no codegen). `tree-record.sh` of the task checkout before (clean, no status lines) `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` and after `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` with no status lines: they match. Each break was applied to one file, the tests run, the file restored, in a driver script outside the repo. The `assert_refused` helper lines (137, 138, 139, 141) are reached from the caller's line listed after the slash where the caller is the item under check.

| item | break | failing line |
|------|-------|--------------|
| tests/acceptance/test_rework.py:137 | rework.py unparsed report raised as NoFixes (code 3) | tests/acceptance/test_rework.py:137 via tests/acceptance/test_rework.py:267 |
| tests/acceptance/test_rework.py:138 | rework.py writes body_text + 'x' before raising NoFixes | tests/acceptance/test_rework.py:138 via tests/acceptance/test_rework.py:283 |
| tests/acceptance/test_rework.py:139 | rework.py main prints 'x' to stdout before the error line | tests/acceptance/test_rework.py:139 via tests/acceptance/test_rework.py:225 |
| tests/acceptance/test_rework.py:141 | rework.py CriterionError message becomes 'bad' | tests/acceptance/test_rework.py:141 via tests/acceptance/test_rework.py:225 |
| tests/acceptance/test_rework.py:145 | rework.py n = count + 2 | tests/acceptance/test_rework.py:149 |
| claim tests/acceptance/test_rework.py:145 | counts headings: rework.py n = len(sections) + 2 | tests/acceptance/test_rework.py:149 |
| claim tests/acceptance/test_rework.py:145 | outside fences: rework.py rework_sections drops the fence check | tests/acceptance/test_rework.py:149 |
| claim tests/acceptance/test_rework.py:145 | not reworkCount: rework.py n = int(row reworkCount) + 1 (the rejected alternative) | tests/acceptance/test_rework.py:149 |
| tests/acceptance/test_rework.py:149 | rework.py n from reworkCount | tests/acceptance/test_rework.py:149 |
| tests/acceptance/test_rework.py:151 | rework.py heading date becomes 2000-01-01 | tests/acceptance/test_rework.py:151 |
| tests/acceptance/test_rework.py:152 | rework.py cells reworkCount = count + 1 (stdout unchanged) | tests/acceptance/test_rework.py:152 |
| tests/acceptance/test_rework.py:154 | rework.py non-numeric reworkCount raises instead of counting 0 | tests/acceptance/test_rework.py:157 |
| claim tests/acceptance/test_rework.py:154 | non-numeric counts as 0: rework.py count = int(count) if count else 0 | tests/acceptance/test_rework.py:157 |
| tests/acceptance/test_rework.py:157 | rework.py count = int(count) if count else 0 | tests/acceptance/test_rework.py:157 |
| tests/acceptance/test_rework.py:158 | rework.py cells reworkCount = count + 1 | tests/acceptance/test_rework.py:158 |
| tests/acceptance/test_rework.py:160 | rework.py drops blank line after Source | tests/acceptance/test_rework.py:167 |
| claim tests/acceptance/test_rework.py:160 | section written: rework.py drops blank line after Source | tests/acceptance/test_rework.py:167 |
| claim tests/acceptance/test_rework.py:160 | row set: rework.py status becomes ready | tests/acceptance/test_rework.py:171 |
| tests/acceptance/test_rework.py:164 | rework.py lint check if True (lint always fails) | tests/acceptance/test_rework.py:164 |
| tests/acceptance/test_rework.py:166 | rework.py joins body and section with one newline | tests/acceptance/test_rework.py:166 |
| tests/acceptance/test_rework.py:167 | rework.py drops blank line after Source | tests/acceptance/test_rework.py:167 |
| tests/acceptance/test_rework.py:171 | rework.py status becomes ready | tests/acceptance/test_rework.py:171 |
| tests/acceptance/test_rework.py:173 | rework.py drops passed review tip; drops pop of own gate; no carry; no void | tests/acceptance/test_rework.py:190 |
| claim tests/acceptance/test_rework.py:173 | acceptance bounce records branchTip as review: rework.py drops passed['review'] = branchTip (row 'acceptance records branchTip as review') | tests/acceptance/test_rework.py:190 |
| claim tests/acceptance/test_rework.py:173 | later bounce carries earlier tips, drops its own: rework.py drops passed.pop(gate) and, separately, replaces the carried dict with {} (rows 'review drops its own...', 'acceptance drops its own...') | tests/acceptance/test_rework.py:190 |
| claim tests/acceptance/test_rework.py:173 | void after a later Re-spec heading: rework.py latest_rework matches Source without checking respec_after (row 'void after a Re-spec heading') | tests/acceptance/test_rework.py:190 |
| tests/acceptance/test_rework.py:186 | per-row breaks above, one per subtest row | tests/acceptance/test_rework.py:190 |
| tests/acceptance/test_rework.py:189 | rework.py lint check if True | tests/acceptance/test_rework.py:189 |
| tests/acceptance/test_rework.py:190 | rework.py drops passed.pop(gate) (rows 1 to 3 of the cases) and the no-carry and no-void breaks | tests/acceptance/test_rework.py:190 |
| tests/acceptance/test_rework.py:192 | rework.py heading ({gate} becomes (review (acceptance rows) | tests/acceptance/test_rework.py:192 |
| tests/acceptance/test_rework.py:194 | rework.py suite keeps every task's group | tests/acceptance/test_rework.py:202 |
| claim tests/acceptance/test_rework.py:194 | only its group copied: rework.py fixes keeps every task's group | tests/acceptance/test_rework.py:202 |
| claim tests/acceptance/test_rework.py:194 | no earlier tips carried: rework.py carries prev tips for suite | tests/acceptance/test_rework.py:202 |
| claim tests/acceptance/test_rework.py:194 | bounced tip from sha: rework.py suite reads the tip key instead of sha | tests/acceptance/test_rework.py:202 |
| tests/acceptance/test_rework.py:200 | rework.py lint check if True | tests/acceptance/test_rework.py:200 |
| tests/acceptance/test_rework.py:201 | rework.py heading ({gate} becomes (review | tests/acceptance/test_rework.py:201 |
| tests/acceptance/test_rework.py:202 | rework.py suite keeps every task's group; suite carries tips; suite reads tip key | tests/acceptance/test_rework.py:202 |
| tests/acceptance/test_rework.py:206 | rework.py replace[k] instead of replace[k - 1] | tests/acceptance/test_rework.py:213 |
| claim tests/acceptance/test_rework.py:206 | item n replaced in place: rework.py replace[k] instead of replace[k - 1] | tests/acceptance/test_rework.py:213 |
| claim tests/acceptance/test_rework.py:206 | new inserted before the anchor: rework.py inserts after the last item even with an anchor | tests/acceptance/test_rework.py:213 |
| claim tests/acceptance/test_rework.py:206 | tagged (rework N): rework.py drops the tag on replace and on insert (two breaks) | tests/acceptance/test_rework.py:213 |
| tests/acceptance/test_rework.py:210 | rework.py lint check if True | tests/acceptance/test_rework.py:210 |
| tests/acceptance/test_rework.py:213 | rework.py replace shifted; insert after last; tag dropped | tests/acceptance/test_rework.py:213 |
| tests/acceptance/test_rework.py:215 | rework.py no-anchor insert uses items[-1][0] | tests/acceptance/test_rework.py:219 |
| claim tests/acceptance/test_rework.py:215 | new goes after the last item without the anchor: rework.py items[-1][0] instead of items[-1][1] | tests/acceptance/test_rework.py:219 |
| tests/acceptance/test_rework.py:218 | rework.py lint check if True | tests/acceptance/test_rework.py:218 |
| tests/acceptance/test_rework.py:219 | rework.py no-anchor insert uses items[-1][0]; tag dropped | tests/acceptance/test_rework.py:219 |
| tests/acceptance/test_rework.py:221 | rework.py writes a partly changed ticket before raising CriterionError | tests/acceptance/test_rework.py:225 via tests/acceptance/test_rework.py:138 |
| claim tests/acceptance/test_rework.py:221 | past the list writes nothing: rework.py k > len(items) check removed; separately a partial write before the raise | tests/acceptance/test_rework.py:225 via tests/acceptance/test_rework.py:137 |
| tests/acceptance/test_rework.py:225 | rework.py past-list check removed; partial write; message changed | tests/acceptance/test_rework.py:225 via tests/acceptance/test_rework.py:137 |
| tests/acceptance/test_rework.py:227 | rework.py drops ', text' from the heading | tests/acceptance/test_rework.py:235 |
| claim tests/acceptance/test_rework.py:227 | --text writes a (review, text) heading: rework.py drops ', text' from the heading | tests/acceptance/test_rework.py:235 |
| claim tests/acceptance/test_rework.py:227 | --text leaves reworkCount unchanged: rework.py sets reworkCount = count + 1 under --text | tests/acceptance/test_rework.py:237 |
| tests/acceptance/test_rework.py:230 | rework.py drops count += 1 (the no-flag row) | tests/acceptance/test_rework.py:234 |
| tests/acceptance/test_rework.py:234 | rework.py drops count += 1 (the no-flag row prints 0) | tests/acceptance/test_rework.py:234 |
| tests/acceptance/test_rework.py:235 | rework.py drops ', text' from the heading | tests/acceptance/test_rework.py:235 |
| tests/acceptance/test_rework.py:237 | rework.py reworkCount bumped under --text | tests/acceptance/test_rework.py:237 |
| tests/acceptance/test_rework.py:239 | rework.py warnings = [] | tests/acceptance/test_rework.py:244 |
| claim tests/acceptance/test_rework.py:239 | warnings go to stderr: rework.py warnings = [] | tests/acceptance/test_rework.py:244 |
| claim tests/acceptance/test_rework.py:239 | not to stdout: rework.py main prints warnings to stdout | tests/acceptance/test_rework.py:243 |
| tests/acceptance/test_rework.py:243 | rework.py main prints warnings to stdout | tests/acceptance/test_rework.py:243 |
| tests/acceptance/test_rework.py:244 | rework.py warnings = [] | tests/acceptance/test_rework.py:244 |
| tests/acceptance/test_rework.py:248 | rework.py drops the --text only with review check | tests/acceptance/test_rework.py:260 via tests/acceptance/test_rework.py:137 |
| claim tests/acceptance/test_rework.py:248 | --text with acceptance-test or suite refused: rework.py drops the text and gate != review check | tests/acceptance/test_rework.py:260 via tests/acceptance/test_rework.py:137 |
| claim tests/acceptance/test_rework.py:248 | --text on text-only: no refused: rework.py agreement check only rejects a missing --text | tests/acceptance/test_rework.py:260 via tests/acceptance/test_rework.py:137 |
| claim tests/acceptance/test_rework.py:248 | no --text on text-only: yes refused: rework.py agreement check only rejects an extra --text | tests/acceptance/test_rework.py:260 via tests/acceptance/test_rework.py:137 |
| claim tests/acceptance/test_rework.py:248 | --rebase is a usage error: rework.py adds a --rebase argument | tests/acceptance/test_rework.py:260 via tests/acceptance/test_rework.py:137 |
| tests/acceptance/test_rework.py:257 | rework.py adds a --rebase argument (row '--rebase'); the other four rows as claimed above | tests/acceptance/test_rework.py:260 via tests/acceptance/test_rework.py:137 |
| tests/acceptance/test_rework.py:260 | rework.py drops the text and gate != review check | tests/acceptance/test_rework.py:260 via tests/acceptance/test_rework.py:137 |
| tests/acceptance/test_rework.py:262 | rework.py unparsed raised as NoFixes | tests/acceptance/test_rework.py:267 via tests/acceptance/test_rework.py:137 |
| claim tests/acceptance/test_rework.py:262 | unparsed exits 2: rework.py unparsed raised as NoFixes (both rows) | tests/acceptance/test_rework.py:267 via tests/acceptance/test_rework.py:137 |
| claim tests/acceptance/test_rework.py:262 | reason on stderr: rework.py unparsed message becomes the path only (row 'no verdict block') | tests/acceptance/test_rework.py:267 via tests/acceptance/test_rework.py:141 |
| tests/acceptance/test_rework.py:266 | rework.py unparsed raised as NoFixes (each row) | tests/acceptance/test_rework.py:267 via tests/acceptance/test_rework.py:137 |
| tests/acceptance/test_rework.py:267 | rework.py unparsed raised as NoFixes | tests/acceptance/test_rework.py:267 via tests/acceptance/test_rework.py:137 |
| tests/acceptance/test_rework.py:270 | rework.py word check dropped (if not v.word) | tests/acceptance/test_rework.py:278 via tests/acceptance/test_rework.py:137 |
| claim tests/acceptance/test_rework.py:270 | a non-bounce word exits 3 even with items: rework.py word check dropped, items copied (rows review, acceptance-test) | tests/acceptance/test_rework.py:278 via tests/acceptance/test_rework.py:137 |
| tests/acceptance/test_rework.py:277 | rework.py word check dropped (each row) | tests/acceptance/test_rework.py:278 via tests/acceptance/test_rework.py:137 |
| tests/acceptance/test_rework.py:278 | rework.py word check dropped | tests/acceptance/test_rework.py:278 via tests/acceptance/test_rework.py:137 |
| tests/acceptance/test_rework.py:280 | rework.py drops the if not fixes raise | tests/acceptance/test_rework.py:283 via tests/acceptance/test_rework.py:137 |
| claim tests/acceptance/test_rework.py:280 | no group for the task exits 3: rework.py drops the if not fixes raise | tests/acceptance/test_rework.py:283 via tests/acceptance/test_rework.py:137 |
| claim tests/acceptance/test_rework.py:280 | nothing written: rework.py writes the ticket before the raise | tests/acceptance/test_rework.py:283 via tests/acceptance/test_rework.py:138 |
| tests/acceptance/test_rework.py:283 | rework.py drops the if not fixes raise; message changed | tests/acceptance/test_rework.py:283 via tests/acceptance/test_rework.py:137 |
| tests/acceptance/test_rework.py:285 | rework.py row lookup takes the first row | tests/acceptance/test_rework.py:289 via tests/acceptance/test_rework.py:138 |
| claim tests/acceptance/test_rework.py:285 | id with no row exits 2: rework.py row lookup takes the first row (rejected alternative) | tests/acceptance/test_rework.py:289 via tests/acceptance/test_rework.py:138 |
| claim tests/acceptance/test_rework.py:285 | missing ticket exits 2: rework.py missing-ticket error raised as NoFixes | tests/acceptance/test_rework.py:292 |
| tests/acceptance/test_rework.py:289 | rework.py row lookup takes the first row | tests/acceptance/test_rework.py:289 via tests/acceptance/test_rework.py:138 |
| tests/acceptance/test_rework.py:292 | rework.py missing-ticket error raised as NoFixes | tests/acceptance/test_rework.py:292 |
| tests/acceptance/test_rework.py:293 | rework.py missing-ticket message drops the path | tests/acceptance/test_rework.py:293 |
| tests/acceptance/test_rework.py:295 | rework.py ignores the lint result | tests/acceptance/test_rework.py:299 |
| claim tests/acceptance/test_rework.py:295 | lint errors exit 4: rework.py ignores the lint result | tests/acceptance/test_rework.py:299 |
| claim tests/acceptance/test_rework.py:295 | lint output on stderr: rework.py LintError(n, '') | tests/acceptance/test_rework.py:300 |
| claim tests/acceptance/test_rework.py:295 | section stays in the file: rework.py restores the original body before raising | tests/acceptance/test_rework.py:301 |
| claim tests/acceptance/test_rework.py:295 | row unchanged: rework.py sets status=rework before raising | tests/acceptance/test_rework.py:302 |
| tests/acceptance/test_rework.py:299 | rework.py ignores the lint result | tests/acceptance/test_rework.py:299 |
| tests/acceptance/test_rework.py:300 | rework.py LintError(n, '') | tests/acceptance/test_rework.py:300 |
| tests/acceptance/test_rework.py:301 | rework.py restores the original body before raising | tests/acceptance/test_rework.py:301 |
| tests/acceptance/test_rework.py:302 | rework.py sets status=rework before raising | tests/acceptance/test_rework.py:302 |
| tests/acceptance/test_run_pass.py:828 | rework.py second _graph_set after the callable; run-pass.py set_row logs twice | tests/acceptance/test_run_pass.py:836 |
| claim tests/acceptance/test_run_pass.py:828 | one graph.sh set of the row: rework.py second _graph_set after the callable | tests/acceptance/test_run_pass.py:836 |
| claim tests/acceptance/test_run_pass.py:828 | one set <id> rework log line: run-pass.py set_row logs the line twice | tests/acceptance/test_run_pass.py:838 |
| tests/acceptance/test_run_pass.py:834 | rework.py lint check if True (driver) | tests/acceptance/test_run_pass.py:834 |
| tests/acceptance/test_run_pass.py:836 | rework.py second _graph_set after the callable | tests/acceptance/test_run_pass.py:836 |
| tests/acceptance/test_run_pass.py:838 | run-pass.py set_row logs the line twice | tests/acceptance/test_run_pass.py:838 |
| tests/acceptance/test_run_pass.py:840 | run-pass.py bounce drops the no-fixes handoff, so the cap handoff fires | tests/acceptance/test_run_pass.py:848 |
| claim tests/acceptance/test_run_pass.py:840 | hands off as no Required fixes before the cap: run-pass.py bounce drops the no-fixes handoff | tests/acceptance/test_run_pass.py:848 |
| tests/acceptance/test_run_pass.py:848 | run-pass.py bounce drops the no-fixes handoff | tests/acceptance/test_run_pass.py:848 |

Two corrections made along the way: the first `assert_refused` took its before snapshot after the run, so it could not fail on a write (found when a write-before-refuse break survived; it now snapshots in `rework()`); and a `suite` row of `test_non_bounce_word_exits_3` was deleted because the missing-fixes exit also gives 3, so no break of the word check could fail it.

At the tip, the final lines above come from `mutation-items.sh` at `78bb6cee`; breaks run before the last two small test additions were re-run for the rows they touch (heading assertions at :192 and :201, run at the tip).

## Invariant check

- Merging stays gated: rework.py writes a ticket file and sets one row; it calls no `gh`, opens, un-drafts, or merges nothing.
- Rules agree across agents: the section-writing rule is stated in rework.py's header; manage.md and the run-pass.py header point to it; the `Source:` delta-base meaning stays in manage.md only where the manager acts on it. I did not grep `agents/` further for the section format beyond the ticket's own search.
- Plugin paths stay portable: the new prompt call uses `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/rework.py"`; `test_allow_coverage.py` and `test_load_budget.py` pass.

## Unverified assumptions added

None. The script runs `ticket-lint.py` and `graph.sh` for real in tests; the stub lint in two cases stands in only for the lint's treatment of fences and for a warning line.

## Defects fixed in code this ticket adds or changes

None beyond the two test-helper corrections above.

## Out-of-scope findings

- `scripts/ticket-lint.py` does not skip fenced code when numbering `## Rework` sections, so a ticket that quotes a `## Rework N` heading in a fence fails lint (`numbering`, `rework`), while `graph.sh` and `verdict.fence_map` are fence-aware. Evidence: ran rework.py on a ticket with a fenced `## Rework 9 - ...` line; lint exited 1 with "rework section numbered 9, expected 3".

## Verdict
verdict: needs_review
tip: 78bb6cee54f1807b104aac5a408cdb98516ee16c
