# ENG-134 acceptance-test report (5)

Verdict: PASS. Tip tested: cb575c12ab2967cd58ed70a68bd293334d750715. No commit made (no test files added).

## Tests written
None. The implementer's `tests/acceptance/test_drive_cost.py` (17 tests) already covers every criterion
observable through the CLI boundary: attribution values for the two-model fixture (W weights, legacy
cache fallback, repeated message ids, zero-W to manager, no cost-state, missing transcript, session=None),
agent types, tickets, window edges, default until, sorted transcript dir, CLAUDE_CONFIG_DIR default,
exits 0/1/2 with one stderr line and no stdout, 4-decimal amounts. Nothing was left uncovered, so
nothing was duplicated.

## Run
- `python3 -m unittest discover -s tests/acceptance -p test_drive_cost.py`: 17 tests OK.
- `test_allow_coverage.py`: 15 tests OK (retro call covered by the allow rule).
- Harness ran; no acceptanceSetup configured.

## Mutation checks (judging the implementer's spec file)
Ran in scratch `mutate-ENG-134` (stdlib-only script, no provisioning needed), 38 breaks to
`scripts/drive-cost.py`, each applied alone and the file restored before the next; script at
`/tmp/cf134-mutate.py`. All 38 killed, each failing on its own assertion (mostly
`test_full_fixture_pins_attribution`, plus the named test):
- W terms: 5m weight 1.0, 1h weight 1.25, cache_read weight 1, output weight 4, input dropped, legacy
  `cache_creation_input_tokens` fallback dropped (`weighted`, lines 173-179).
- Last cost-state replaced by first (`read_transcript` line 195); every record counted (line 200, also
  `test_repeated_message_id_counts_once`); first record of an id wins instead of last.
- Other model's W in the split (`split_costs` line 232); zero-W cost dropped (line 234); no-cost-state
  logged cost doubled (line 265); missing flag not set for `cost=-` (line 267); missing transcript
  cost dropped from unattributed (line 250).
- Log parsing: `session=None` counted as a session; its cost not orphaned; non-pass lines counted in passes.
- Window: since exclusive, until exclusive (`test_window_edges_are_inclusive`); last transcript dir
  instead of first; CLAUDE_CONFIG_DIR ignored.
- Agent type: `code-factory:` prefix kept; simplify case-sensitive (rejected alternative); simplify
  applied to any agent type; unparseable meta gives general-purpose instead of unknown.
- Tickets: dups not deduped; no trailing word boundary; no leading word boundary; no even split;
  per-ticket divides by all rows; `-` counted in tickets; idPrefix ignored.
- Output/exits: 5 decimals; unattributed omitted from total; logged total skips amounts; exit 1 as 2;
  since-after-until allowed; file PROJECT_DIR allowed; compact date accepted.
Scratch reset: `git diff --exit-code` clean after the run; scratch removed with `checkout.sh remove`.
Task checkout before and after: `git status --porcelain --untracked-files=all` empty both times;
`git diff --binary HEAD | git hash-object --stdin` = e69de29bb2d1d6434b8b29ae775ad8c2e48c5391 both
times (match).

## Failures
None.

## Not expressed in this harness
The `agents/retro.md`, `commands/upgrade.md`, `docs/guide.md` and CHANGELOG criteria (prompt text; the
project forbids wording tests). The real-logs baseline criterion is the implementer's recorded run.
