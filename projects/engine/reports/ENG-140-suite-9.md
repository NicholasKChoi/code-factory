# ENG-140 CI-parity suite gate (suite-ENG-140)

Verdict: **PASS**

- Branch: eng-140-drive-file-respect-question-bot-manual
- Tip SHA verified in scratch: ca4686259dfef056efe6d7db26c5b76b51869a76
- Base: main (diff checked as origin/main...HEAD)
- Scratch: /home/choin/git/code-factory/.claude/code-factory/worktrees/suite-ENG-140 (removed after this report)
- Log: /tmp/suite-ENG-140/suite-ENG-140.unit.log

## Commands run

- `commands.acceptanceSetup`: empty, not run.
- `commands.codegen`: empty, not run. Tree stayed clean.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`), via run.sh, full command:
  `Ran 114 tests in 6.583s` / `OK (skipped=37)`
- Skips: all 37 are `discord.py not installed`. This is the known local tooling gap in REPO.md (CI installs it). The branch changes no `bot/` file (changed files: CHANGELOG.md, commands/drive.md, commands/file.md, docs/guide.md, migrations/010-question-bot-mode.sh, templates/PROJECT.md), so the skipped tests do not cover this diff.
- `git status --porcelain --untracked-files=all` after the run: empty (clean).

## Failures

None.

## Environment

- Runtime: no `package.json`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` in the repo, so there is no declared version to compare. `shellSetup` is empty. Installed: Python 3.12.3.
- Environmental: 37 bot tests skipped for missing `discord.py` (install in CI only; see REPO.md Tooling gaps).

## Not covered by this gate

- `commands.acceptance` (`tests/acceptance`) was not run; the suite gate runs `commands.unit` only. Migration `migrations/010-question-bot-mode.sh` has no unit coverage here. Acceptance is for acceptance-test to run.
