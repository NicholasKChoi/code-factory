# ENG-188 docs report

- Ticket: ENG-188
- Branch: eng-188-guide-document-pass-driver-script
- Tip: b00bdeac81f82485321c44afb5b3567bee917d2c
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-188-guide-document-pass-driver-script

## Docs touched

- `docs/guide.md`: Flow intro, `LOOP` table row, `driveOnAnswer` drive paragraph (one sentence added).

## Doc claims

- "fresh passes that `scripts/drive-loop.sh` starts: a `claude -p` session, or, for a `run` pass when `REPO.md` sets `passDriver: script`, `scripts/run-pass.py`." True per `scripts/drive-loop.sh` header, Pass driver.
- "with `passDriver: script`, a `run` pass of a loop without `--lean` runs `run-pass.py` instead": drive-loop.sh Pass driver ("a pass of a loop without --lean whose next.sh pick is `run` runs `python3 scripts/run-pass.py`").
- "its agents still run as `claude -p --agent` sessions, with no manager session around them": `scripts/run-pass.py` header ("Each agent runs as a headless `claude -p --agent` session", "no model call of its own").
- "a driver exit of needs-manager falls back to the usual `drive once` session for that pass": drive-loop.sh Pass driver ("Exit 10 (needs-manager) then ... runs the usual `drive once` session as the same pass"); run-pass.py header ("10 needs-manager").
- "`passDriver` in `REPO.md` (default `session`, read once at loop start)": `templates/REPO.md` `passDriver: session`; drive-loop.sh ("reads `passDriver` once, at start").
- "`--lean` passes, every other pick, and loop-start discovery stay sessions": drive-loop.sh Pass driver ("every other pick, every --lean pass, and loop-start discovery run sessions").
- `run-pass.py` added to the LOOP helper-scripts column: drive-loop.sh invokes it.

## Removed claims

- "run headless, in fresh `claude -p` passes that `scripts/drive-loop.sh` starts" (every headless pass is a `claude -p` session): contradicted by drive-loop.sh Pass driver, replaced above.

## CONTEXT.md Design docs rows

None.

## Checks

- Lint (`commands.lint`) checks only scripts, not docs; not run. No codegen set. Search at base: `docs/` and `README.md` had no other `passDriver` or `run-pass` mention; the remaining `claude -p` mentions (lines 474, 481 region) are about session passes and were left untouched. The ENG-187 foreground-agents sentences are unchanged. No relative links added.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: b00bdeac81f82485321c44afb5b3567bee917d2c
