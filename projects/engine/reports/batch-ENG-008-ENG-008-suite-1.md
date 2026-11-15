# Suite report: ENG-008 (docs only, standalone batch)

Verdict: **PASS**

- Branch: eng-008-document-managers-and-footer-hook (top of stack)
- Tip SHA: b26a5fbeea2a41d65f419bc5cd3dece8e2c3ef00 (verified present; worktree HEAD matched)
- Base: origin/main (7c381d3 at fetch time; the tip is based on main per the manager's batch note)
- Worktree: `/home/choin/git/code-factory/.claude/code-factory/worktrees/suite-ENG-008` (detached, removal attempted after this report)

## Command

`commands.unit`, run exactly as REPO.md declares it, through `scripts/run.sh` in the worktree (`commands.shellSetup` is empty):

    python3 -m unittest discover -s bot/tests

Log: /tmp/suite-ENG-008-unit.log

Summary line:

    Ran 71 tests in 1.007s
    OK (skipped=18)

Exit code 0. 53 passed, 18 skipped. The 18 skips are the discord.py tests (REPO.md Tooling gaps, known environmental). The count of 71 matches the `commands.unit` comment in REPO.md.

## Also run: commands.lint (CI parity)

`.github/workflows/ci.yml` runs lint, unit, and acceptance on PRs. Lint was run through run.sh with the REPO.md `commands.lint` string. Log: /tmp/suite-ENG-008-lint.log. Exit code 0, no output.

Not run: `commands.acceptance`. Per common.md, only acceptance-test runs it, and this docs-only batch has no harness change. CI will run it on the PR.

## Setup steps

- `commands.acceptanceSetup`: empty, not run.
- `commands.codegen`: empty, not run.
- `git status --porcelain` in the worktree after the runs: clean.

## Failures

None.

## Environment

- Runtime: Python 3.12.3 installed. The repo declares no runtime version (no `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` at the worktree root), so there is no mismatch. CI pins Python 3.12 in ci.yml, which matches the installed version.
- Discord tests skipped (18): discord.py not installed in this sandbox. Known per REPO.md.
- `CLAUDE_PLUGIN_ROOT` was unset in this session. run.sh was invoked from the worktree's own `scripts/run.sh`, which is the code under test.

## Not covered by this verdict

- `commands.acceptance` (CI runs it; not run here, see above).
- REPO.md "CI behavior" says there are no GitHub Actions workflows, but `.github/workflows/ci.yml` exists on main and runs on PRs. The REPO.md note is stale. Out of scope for this batch; the manager should update it.
