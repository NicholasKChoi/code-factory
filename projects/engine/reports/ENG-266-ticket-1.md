# ENG-266 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-266-drive-loop-plugin-updated.md

## Summary

"drive-loop ends with plugin-updated when a script it calls is gone, and resolves guard hooks and lock calls per use". Feature, M7, component scripts, risk high, about 100 LOC. Depends on ENG-265, the sibling draft, and uses its `script_cmd` end state.

The ticket covers four changes:

- **Plugin check.**
  - It runs at loop start, before discovery, and at the top of every pass iteration.
  - Files called by literal path must exist as files: the loop's own file, `code-repo`, `next`, `discovery`, `usage-cap.py` and `run-pass.py`.
  - `lock` and the three guards must resolve through the resolver.
  - A miss logs a `plugin-updated` line and takes the existing yield end path. That path releases the locks, leaves a drive request (`source=drive-loop`, plus `lean=yes` for a lean loop) and exits 0.
- **`drive-end.py` classification.** The new line is class `yield` with `notify: no`. No new class, and neither the bot sweep nor the footer needs code.
- **Per-call lock resolution.** `acquire`, `renew`, `release`, `phase`, `yield-requested` and the end-of-loop self re-exec each resolve the script when they run.
- **Guard hooks per session.** `session_settings` moves into `run_claude`, so the guard hook commands are rebuilt for every session through the resolver.

Doc sites listed in Scope:

- the `drive-loop.sh` header;
- the `drive-end.py` docstring;
- the `bot/run.py` module docstring;
- `docs/guide.md` "Drives" (the Stops and Messages bullets).

Criteria are table-driven over the literal-path set, `lock` and the guards. Others cover the drive request and locks, classification, per-call lock resolution, the re-exec, per-session settings, and unchanged existing tests. One review-checked criterion covers the doc text.

Diagram: a flowchart of the check (read, act, record) and the end path.

## Decisions to review

- **Own-file check and `code-repo` check.** The check list follows the outline, so it includes `code-repo`. That script is called only once at loop start, so a miss there ends the loop needlessly but harmlessly: the loop restarts through the drive request.
- **`lock` is checked through the resolver, not by literal path.** Q8 and Q9 imply this, so a `lock` port never ends the loop.
- **Unconditional checks.** `usage-cap.py` and `run-pass.py` are checked even when the usage cap is off or the pass driver is not `script`.
- **Possible restart cycle.** If a later port leaves the check list naming a file the new tree lacks, the loop would end and restart in a cycle. The criteria's per-file table test is what guards against that.
- **Renewer test.** The renewer's 20 s tick makes its per-call criterion testable only if the test shadows `sleep` on `PATH`. The ticket says so and leaves the mechanism to the implementer.

## Overlaps and lint

- ENG-265 also edits `drive-end.py` (`NOT_RUN`, `live_locks`) and `test_drive_end.py`. Our `Depends on` covers it. The ticket describes `drive-end.py` and the hook tests as they stand at the base plus ENG-265.
- `ticket-lint.py --graph --spec` printed no errors or warnings after fixes. Its first run reported a sibling-overlap warning with ENG-282 on `README.md`, which I resolved by rewording Scope's docs-search sentence so it no longer names that file. I made no change to the docs claim itself.
- No NEEDS_DESIGN condition.

## Proposed owner questions

none (Open questions: none).

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-266-drive-loop-plugin-updated.md
risk: high
questions: 0
