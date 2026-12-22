# ENG-265 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-265-script-resolver.md

Summary: "Add scripts/plugin.py script_cmd and switch every Python, bot, and hook caller to it". Type Feature, M7, component scripts, risk high, about 150 logic lines, Depends on none. The ticket adds `scripts/plugin.py` (`script_cmd`, `RENAMES`) and switches 15 Python callers, the embedded Python in `retro-gather.sh`, the bot (`plugin_cmd` in `bot/run.py`), and the hook (`scriptCmd` in `hooks/register.ts`). Scope has a per-file table of call sites and callees. The criteria cover the resolver's three cases plus `.py` wins, symlink and directory, and the run to run-command rename; a per-call-site test with the callee present only as `.py`; unchanged messages; the literal `python3`/`bash` word in printed commands; both-form parsers for `drive-end.py` `NOT_RUN` and the `rebases.py` head-of line; per-launch bot resolution; and the `retro-gather` call. Diagram: a Mermaid flowchart, since it crosses scripts, bot, and hook. Open questions: none.

Notes for the manager:
- Q1 applied: B changes no callee name in any message. It only widens the two parsers found (`drive-end.py` `NOT_RUN`, `rebases.py` head-of match) to accept both forms, so they are ready before any port prints a `.py` name. The implementer re-greps for other parsers.
- Q7 applied: printed strings in gate, babysit, and open-pr use the literal `python3` or `bash`. `control.py`'s two printed strings use `shlex.join(script_cmd(...))`, as the design says, since the owner runs them from a normal shell.
- `next` and `design-ahead` have a `.py` and a wrapper `.sh` at the base, so `script_cmd` now runs the `.py` directly. The wrappers only pass through, so callers see no difference.
- The hook uses `$.fs.exists` (async, already used in `register.ts`), not the design's `fs.existsSync`. Scope says "the file's existing `$.fs.exists`".
- Lint warning left standing: `review-only` on the hook criterion. `hooks/register.ts` has no test harness and no type-check config in the repo (`types/index.d.ts` only). The plan accepts review reading it. Say if you want a harness added.
- Risk to check: allow rules use the logical path (`cd && pwd`), while the design's `script_cmd` uses `Path.resolve()`. They differ if the plugin root has a symlinked component, so a printed command would then miss its allow rule. Listed under Unverified assumptions. Existing printed strings use `abspath`, not `resolve`.
- Overlap: none found. The ENG-264 ticket file was not present when I wrote this. Observation for ENG-264's author: `tests/acceptance/test_model.py` already exists at the base (for `scripts/model.py`, the agent model chooser), and the plan names a new `test_model.py` for the checker.
- Tests that need `plugin.py` copied: `test_drive_end.py` `plugin_copy` and `test_retro_gather.py` `RetroCase.setUp`. Tests that patch `run.DRIVE`/`run.LOCK` (`bot/tests/test_discord.py`, `test_drive_end_sweep.py`) move to the new seam. The bot test runs only in CI because `discord.py` is absent locally.
- Invariants field: "No owner answer is lost; Merging stays gated". Lint passes with these after I reworded the Docs paragraph so it names no prompt-directory paths. The search over docs, README, prompts, and the design found nothing made untrue.
- I did not run the spec-gate self-check (`high` ticket; spec-gate runs it). No scratch checkout created. `checkout.sh scratch` was not called.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-265-script-resolver.md
risk: high
questions: 0
