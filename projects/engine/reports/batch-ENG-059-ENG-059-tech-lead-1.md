# Tech-lead gate: batch ENG-059-ENG-059

Decision: **no blockers, no untested hotspots; draft PR opened.**

## Opened PRs (bottom to top)

- ENG-059: https://github.com/NicholasKChoi/code-factory/pull/109 - base `main` - **new** - head pushed `d03bfc0ba35a922dfa5b9cd79c47f0a44f3eb1d9` (draft)

### Merge risk
**low** - a revert fully undoes it, it touches no public surface or `criticalPaths` symbol, and tests pin the boot-start helper

### Review focus
No hotspots: the helper only calls the existing detached `start_drive` per opted-in project inside a per-project try/except, and tests pin its de-duplication, opt-out skip, `--from-answer` flag, logged reason, and failure isolation; the one-call placement past the reconnect guard is a single line.

## Reviewed

- Commit range `ba7f9db..d03bfc0` (6077767, d03bfc0), stack check passed (single member, diff holds only this task).
- Files: bot/run.py (+18), bot/tests/test_discord.py (+63), docs/guide.md (+6/-4), commands/manage.md (+2/-2), CHANGELOG.md (+3). Reviewable +29/-6 excluding tests.
- Invariants checked: No owner answer is lost (Sync path untouched; boot start runs after every sync starts), Rules agree across agents (manage.md Fresh-session loop updated; pipelines/debug.md and README make no exclusive claim), Merging stays gated (no new gh calls; uses the existing drive loop), State upgrades (no template or state change).
- Unverified assumption read in scripts/drive-loop.sh: `--from-answer` touches `.rerun` and exits 0 when the flock is held, and exits 0 when lock.sh reports a manager. Confirmed by reading; carried to the PR as a Preview check.
- Issue line: only ENG-059 names `GitHub issue #99`, so it carries `Fixes #99`.

## Non-blocking notes

- BootDriveTest (like every discord-gated test) skips both locally and in CI: `.github/workflows/ci.yml` does not install discord.py. Implementer and review ran it with stub modules (3/3 pass). The tests pin the behavior only where discord.py is installed; installing bot/requirements.txt in CI would close that gap (backlog candidate, pre-existing).
- templates/PROJECT.md:15 comment still says "an owner answer starts scripts/drive-loop.sh"; it was already incomplete (slash filing, discovery) and is not a contradiction, but could mention boot.
- commands/manage.md:874 rewrapped line runs past the surrounding width.
- PR body omits the Claude Code attribution line, since the stack footer must run to the end of the body.
