# Tech-lead report: ENG-319

Decision: no blockers, no untested hotspots. Draft PR opened.

## PR
- https://github.com/NicholasKChoi/code-factory/pull/400 (base main), new, head f2228576ba6f545107475aa3a1193cbb4cc10a63

### Merge risk
**medium** - tightens the accepted input of a CLI (`serve.py start|stop|status <port>`); backward-compatible for every canonical port, and a revert undoes it.

### Review focus
- `scripts/serve.py:43-48` - a regex that is too loose lets a path-like port reach the pid-file path and `stop` kills an unrelated process group - check `fullmatch` with an ASCII class and the 65535 bound - pinned by `tests/acceptance/test_serve.py`: test_traversal_port_touches_nothing_outside_the_state_dir

## Reviewed
Range origin/main..f2228576 (2 commits), 3 files: scripts/serve.py (+15), tests/acceptance/test_serve.py (+61), references/common.md (+1/-1). Single task, no stack.

## Notes
- No invariant, security, irreversibility, or contract issue. Validation runs before any path is built in all three subcommands; usage errors still precede it.
- serve.py is not a criticalPaths entry.

## Verdict
verdict: OPENED
pr: ENG-319 400 f2228576ba6f545107475aa3a1193cbb4cc10a63 new
