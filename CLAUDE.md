# code-factory

- This is a public repo (`NicholasKChoi/code-factory`) with one maintainer.
- Work directly on `main`: commit there and push to `origin/main`. No feature branches or PRs.
- Stage with `git add -u` or explicit paths, never `git add -A`. The sandbox mounts `/dev/null`
  placeholders over dotfiles in the repo (`.bashrc`, `.gitconfig`, `.claude/settings.json`, ...), and
  `-A` fails on them.
- Check a changed Python script (`scripts/`, `bot/`, `tests/`, `migrations/*.py`) with
  `python3 -m py_compile`. A `migrations/*.sh` is frozen and not edited; if one must change, check it with
  `bash -n` and `shellcheck -S warning`. CI runs these checks. Then run a changed script in a
  scratch repo under `$TMPDIR` before committing. A script with cases in `tests/acceptance/` is also
  checked by `commands.acceptance` (`python3 -m unittest discover -s tests/acceptance`).
- Run the whole acceptance suite locally with `python3 scripts/test-parallel.py` (one process per module, `-j`
  to cap it); `unittest discover` runs it on one core and takes about five times as long.
- Before committing a change to `commands/`, `agents/`, `pipelines/`, or `references/`, run
  `python3 -m unittest discover -s tests/acceptance -p 'test_load_budget.py'` and the same command with
  `-p 'test_allow_coverage.py'`. CI runs both, and a red main turns every open PR red.
- An acceptance test that starts a background process owns its teardown. Register a cleanup
  (`addCleanup`, or the case's own `stop`) that kills the process's whole process group, not only the
  recorded wrapper pid: the wrapper's child can outlive a signal to the wrapper alone, and its loop keeps
  running after `ScratchCase` (`tests/acceptance/fixture.py`) removes the scratch dir it runs in. Let the
  group kill tolerate a group that is already gone, then assert the process is gone so a survivor fails
  the test instead of leaking. `BotCase.stop` in `tests/acceptance/test_question_bot_stale.py` is the
  example: it kills each recorded wrapper's group with `os.killpg`, ignores `ProcessLookupError`, and
  asserts the bot's lock is free.
- When a change alters a `REPO.md` field or section format, grep `agents/` and `commands/` for every
  reader of it and update them in the same commit.
- When a change alters a `REPO.md` field, a state file format, or the state dir layout, add a
  migration in `migrations/` and bump `stateVersion` in `templates/REPO.md` (commands/upgrade.md,
  Writing a migration).
- Never write a test that asserts wording in a command, agent, or pipeline file. When a prompt step is
  mechanical enough to need a test (file bookkeeping, a fixed decision table, a command sequence),
  move it into a script under `scripts/` with a header that states its contract, test the script,
  and have the prompt call it.
- Refer to plugin files as `${CLAUDE_PLUGIN_ROOT}/...` in commands and agents, never by absolute path.
- Plugin fixes often start from a session in another repo. Transcripts live at
  `~/.claude/projects/<dir>/<session-id>.jsonl`; extract the user and assistant turns with a script
  instead of reading the raw file.
- `integrations/<tool>/` holds UI glue for outside tools (herdr). An integration reads engine state only
  through a typed view in `scripts/` (`scripts/managers.py`), never lock files, state files, or other
  scripts' JSON. The view gets acceptance tests; the integration gets none: CI type-checks it in pyright
  strict mode (`pyrightconfig.json`), so a renamed view field fails the build.
