# ENG-188 review 3

Tip reviewed: b00bdeac81f82485321c44afb5b3567bee917d2c (full review against base main; no prior review report existed to delta from).

## Blocking findings

None.

## Acceptance criteria

1. Flow intro no longer says every headless pass is a `claude -p` session; states the `passDriver: script` exception (docs/guide.md:71-73). Matches drive-loop.sh header, Pass driver. Pass.
2. `LOOP` row (docs/guide.md:142) names `run-pass.py` and `passDriver`, states when it runs (`run` pick, no `--lean`, `script`), and the needs-manager fallback (exit 10 runs the usual `drive once` session as the same pass). Agents as `claude -p --agent` sessions with no model call of its own matches the run-pass.py header. Pass.
3. Drive paragraph (docs/guide.md:453-455) states `passDriver`, default `session` (templates/REPO.md:15), read once at start (drive-loop.sh), and that `--lean`, every other pick, and loop-start discovery stay sessions. Pass.
4. Each claim read against drive-loop.sh, run-pass.py, and templates/REPO.md: field name, default, exit-10 fallback all true. Pass.
5. Only docs/guide.md changed (`git diff --stat`: 1 file, +6/-3). The foreground-agents and context-cap sentences are untouched. Pass.
6. No INVARIANTS.md regressions: docs only; "Merging stays gated" is not touched. Pass.

## Doc claims check

Every claim in the implementer's Doc claims list holds against the cited code. A grep of `docs/` and `README.md` finds no other statement that all passes are sessions; the other `claude -p` mentions (line 477) concern session passes.

## Bot, lint

No `reviewBot` use for docs; `commands.lint` covers scripts only, no scripts changed. Not run.

## Non-blocking notes

- docs/guide.md:455 runs long because the new sentence was appended to the line that continues into "Each pass loads only code-factory...". The ticket limits edits to that sentence region, so it is acceptable.
- "Each pass loads only code-factory and builtin plugins" still holds for driver passes, since the driver gets the same plugin/MCP flags through CODE_FACTORY_DRIVE_CLAUDE_ARGS.

## Coverage

Diff, drive-loop.sh header, run-pass.py header, templates/REPO.md. No UI, no tests run. The scratch checkout will be removed after the report is written.

## Verdict
verdict: APPROVE
tip: b00bdeac81f82485321c44afb5b3567bee917d2c
