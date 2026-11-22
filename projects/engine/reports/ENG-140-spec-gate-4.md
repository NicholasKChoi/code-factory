# ENG-140 spec-gate 4

Verdict: READY

Lint: clean (rc 0). Read at the ENG-128 branch tip, since ENG-128 is not yet merged.

The gap from gate 2 is closed. Scope now says how the agent tells a skip from a start (exit 0 with a stdout line starting `skipped:`). It also says the skip reply omits the `control.py` stdout. The `question-bot.sh` start branch at the tip prints `skipped: <dir>/PROJECT.md sets questionBot: manual, so the owner runs the bot` and exits 0 with `--respect-manual`, so the quoted prefix is correct. The base prose the ticket describes matches the tip: `drive.md` lines 38-44 and `file.md` lines 45-50. The scope's search paths now match criterion 3.

## Gaps

none

## Notes

- `commands/drive.md` line 2 (`description:`) and `docs/guide.md` line 56 say "the question bot starts it". That is true on `auto` and not wrong enough to block. The implementer may soften both while editing.
- `docs/guide.md` line 347 (step 3) and `templates/PROJECT.md` lines 19-20 say "the manager never starts it". Both are in Scope.
- `commands/manage.md` line 498 (the normal-shell command without `--respect-manual`) is intentional and out of scope.
