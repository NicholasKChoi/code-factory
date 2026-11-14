# Backlog

- Build an acceptance harness: scripts are tested by hand in a scratch repo under `$TMPDIR` (CLAUDE.md),
  so the acceptance gate reports SKIPPED on every ticket. A `tests/` runner that builds a scratch code
  repo and state clone and runs each script's commands would let it check them. Evidence: no tests
  outside `bot/tests/`; scripts/ has 17 untested shell scripts.
- Add shellcheck to `commands.lint`: lint is only `bash -n`, which misses unquoted expansions and
  failed-`cd` cascades. Evidence: `shellcheck` not installed; a stray empty commit (0f9ec67) came from a
  test whose `cd` failed and whose next `git commit` ran in this repo.
