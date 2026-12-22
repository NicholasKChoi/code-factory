# ENG-265 ticket report 4 (re-spec 2)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-265-script-resolver.md

## Summary

The ticket is "Add scripts/plugin.py script_cmd and switch every Python, bot, and hook caller to it". Component: scripts. Size: about 160 LOC, up from 150 because of the new `exec` form. Depends on: none. Risk: high. I re-specced it against the five gaps in spec-gate report 3:

1. [mechanical] I added `tests/acceptance/test_take_request.py` to the tests that move to the new bot seam. Every `run.DRIVE`/`run.LOCK` use now moves, including `test_discord.py`'s setUp swaps and its `mock.patch.object(run, "LOCK", ...)` case. The finding also flagged `test_discord.py`'s `LOCK_SH`. That is a test-local path that runs the real `lock.sh` directly, so it is not a bot seam and the ticket says it stays. A test that stubs `drive-loop` but runs the real `lock` builds a temp dir that holds both: the stub, plus a copy of `scripts/lock.sh`, which sources no other script.
2. [mechanical] The bot seam is now named: a module-level `SCRIPTS_DIR` in `bot/run.py`, which `plugin_cmd` reads as a module global at each call. A criterion fails if `plugin_cmd` reads it at import or takes it as a default argument. While checking this I also fixed an error the ticket had: `lock_sh` is not detached. It uses pipes and `LOCK_READ_TIMEOUT`. Only `start_drive` is detached.
3. (untagged; re-explored) The repo has no TypeScript test runner: no package.json, and CI runs only Python. So I moved the interpreter choice out of the hook and into tested code:
   - `scripts/plugin.py` gains a private command form, `python3 plugin.py exec <name> [args...]`. It calls `script_cmd` and replaces itself with the result via `os.execvp`, so the callee keeps the same pid, stdout, stderr and exit code.
   - Its exits: 127 with stderr naming the base name when neither file exists; 2 on a usage error.
   - The hook's `scriptCmd(name)` returns `['python3', '<root>/scripts/plugin.py', 'exec', name]`.
   - A new `test_plugin.py` criterion covers it: with only `.sh` present it runs under bash; after a `.py` is added, the next run uses Python; with neither it exits 127 naming the base name; it exits 2 on a usage error.
   - The Unverified assumption changed from `$.fs.exists` to two things: `$.process.run` finding `python3` on PATH, and its timeout kill reaching the exec'd process.
4. [mechanical] `Driver.script` now passes `what` as `<name>.sh` for every callee in the ticket, and `sh`'s argv-basename fallback is never used for script calls. A new criterion checks it: a failing stub `<name>.py` behind a checked call such as `graph` or `code-repo` reports `<name>.sh exit N`. The criterion does not use `lock`, as the finding suggested, because every `lock` call in run-pass is `check=False` and so never raises that text. I also stated how the `.py`-only `ticket-lint.py` calls keep their path once the old path-building `Driver.script` is folded in.
5. [mechanical] Criterion 3 now covers only rows whose caller runs the callee. It lists the print-only rows and points them at the printed-command criterion: `gate.py` merge and checks-evidence, `babysit.py` checks-evidence, ci-wait and merge, `open-pr.py` merge and checks-evidence, and `control.py` drive-loop and question-bot. `gate.py`'s table row now also lists merge and checks-evidence, which the printed-string rule already named.

I added `## Re-spec 2 - 2026-12-21` and tagged the changed criteria and Scope lines `(respec 2)`.

## Diagrams

The cross-component flowchart is kept, and its hook edge is updated to go through `plugin.py exec`.

## Lint

- `ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main <ticket>`: no errors.
- One warning stands: review-only, on the hook wiring criterion. It now covers only the wiring, meaning that the six hook calls go through `scriptCmd` and that the error text names the base name. No test runner the repo has can run `hooks/register.ts`. The interpreter decision behind it is tested through `plugin.py exec`.
- I ran the pattern searches for gap 1 (`run.DRIVE`, `run.LOCK`, `LOCK_SH` across `bot/` and `tests/`). They found no sites beyond those now listed.

## Open questions

None.

## Overlap and follow-up

- No overlap with other tickets.
- **Designer follow-up:** the M7 design's line on the hook says `hooks/register.ts` `scriptCmd` checks `fs.existsSync` per call. That now describes the rejected approach. The ticket keeps the design name `scriptCmd` and the resolve-per-call behavior, but moves the check into `plugin.py exec`. The design doc should be updated to match, and `plugin.py exec` may belong in CONTEXT.md Key surfaces if later guard-hook work uses it.

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-265-script-resolver.md
risk: high
questions: 0
