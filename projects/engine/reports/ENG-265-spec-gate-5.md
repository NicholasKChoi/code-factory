# ENG-265 spec-gate report 5

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-265-script-resolver.md (risk high, base origin/main, after re-spec 2)

Checks run: `ticket-lint.py` gave no errors and one warning (review-only on the hook wiring criterion, judged below). I read `bot/run.py`, `hooks/register.ts`, `scripts/run-pass.py`, and the design's M7 lines on the bot and hook at origin/main. I grepped `bot/`, `tests/`, and `scripts/*.py` for `run.DRIVE`, `run.LOCK`, and quoted `*.sh` callees. No scratch checkout was needed.

All five gaps from spec-gate report 3 are closed by re-spec 2:
- `SCRIPTS_DIR` is the named bot seam, read per call.
- `test_take_request.py:35`, `test_drive_end_sweep.py:35,56`, and `test_discord.py` (setUp swaps at 322, 356, 672 and the `LOCK` patch at 1001) are all listed as moving.
- `Driver.script` passes `what` as `<name>.sh`, with a criterion.
- Print-only rows are split from stub-running rows.
- The hook's interpreter choice moves into `plugin.py exec`, with a `test_plugin.py` criterion.

## Notes

- The hook criterion is still review-read, which is the lint warning. The decision (which interpreter, resolved per run, exit 127 and 2) is now proven by the `exec` criterion. What review reads is only the argv wiring in `register.ts`: `python3 <root>/scripts/plugin.py exec <name> <args>`. No runner in the repo executes TypeScript, so this is acceptable and not a gap.
- `design/M7.md` line 69 (`scriptCmd` with `fs.existsSync` per call) is untrue once this lands. The ticket's "Docs" paragraph says no doc needs an edit, while its hook paragraph says the report flags the design for the designer. The design file lives in the state dir, so an implementer cannot fix it in the code repo. Have the designer update that line at hand-off. The ticket's Docs paragraph could say so.
- `test_discord.py` runs only in CI where `discord.py` is installed. The bot launch hotspot is proven only there, and the ticket already asks the implementer's report to record this.
- Scope's table matches the base. `run-pass.py` has `Driver.script` (line 229), `sh` (232), and `bash` (241, `what=name`). `bot/run.py` has `DRIVE` and `LOCK` at 55-56 and uses them at 107 and 180. `hooks/register.ts` has the six `bash` argv's and the `lock.sh status failed` error at 115. A grep of `scripts/*.py` and `bot/*.py` for other quoted `.sh` callees found none the table omits.
- Risk `high` is right: `lock` launches in the bot and hook change, and `lock.sh` callers change.

## Verdict

verdict: READY
