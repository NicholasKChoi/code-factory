# Suite report: batch ENG-176-ENG-176 (ENG-176)

Branch `eng-176-discovery-record-scanned-sha`, base `main`, tip `93649db59c3aa1b36c79df48eea848290e655d42`.
Scratch checkout `suite-ENG-176-ENG-176` at that SHA, created with `checkout.sh scratch` (exit 0).

## Run

- Command: `python3 -m unittest discover -s bot/tests` (REPO.md `commands.unit`), run through `run.sh`.
- Log: `/tmp/cf-scratchpad-ENG-176/suite-ENG-176-ENG-176/unit.log` (outside the scratch checkout).
- Summary line: `Ran 113 tests in 6.619s` / `OK (skipped=36)`.
- Skips: all 36 are `discord.py not installed` in `test_discord.py`, the known tooling gap in REPO.md
  "Tooling gaps". Their absence is environmental and does not fail the run. The bot tests that did run
  are the ones this ticket's files do not touch.
- `commands.acceptanceSetup` and `commands.codegen` are empty, so neither ran.
- Scope note: the ticket changes `scripts/discovery.sh`, `pipelines/discovery.md`, `docs/guide.md`, and
  `tests/acceptance/test_discovery.py`. The gate's command is the unit suite only. The acceptance harness
  (`commands.acceptance`) was not run by this gate; the acceptance file is covered by the acceptance-test
  run, not here.
- Tree after the run: `git status --porcelain` is empty (clean).

## Environment

- No runtime is declared: no `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or
  `go.mod` in the checkout. `commands.shellSetup` is empty. Python 3.12.3 was used. Nothing to mismatch.

## FAIL

None.

## Verdict

verdict: PASS
sha: 93649db59c3aa1b36c79df48eea848290e655d42
environment: ok
