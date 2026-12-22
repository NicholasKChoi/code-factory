# ENG-264 spec gate (report 3)

Ticket-lint printed no errors or warnings.

I checked these against origin/main:
- `Scratch.run` is at `fixture.py:89`, currently always `bash`, and joins `PLUGIN_ROOT` with `path`. An absolute old-scripts path works through `os.path.join`.
- `_Template` registers `atexit`, so the cleanup pattern the ticket cites exists.
- `ci.yml` has exactly two `actions/checkout@v7` steps, in the `check` and `acceptance` jobs.
- `scripts/*.sh` at 42dbe68 number 42.
- `tests/acceptance/test_model.py` exists. The module name `modelcheck` avoids the shadowing.

All 17 items pass. Risk `standard` is right: the ticket touches no critical path.

## Notes
- `design/M7.md` says `old_scripts` extracts "into the scratch root". The ticket extracts to a process-lifetime directory outside any `Scratch` root, so one scratch's cleanup cannot remove it. The ticket's choice is the sound one. The design sentence is now slightly stale and could be aligned later.
- Scope does not say whether `origin.path` and `script` are validated beyond being required keys of the right type. Required-key and type validation covers the design's key table, so this is not blocking.
- The "override the resolved script paths and history repo" hook has no fixed API. The implementer picks one, and the toy test exercises it.

## Verdict
verdict: READY
