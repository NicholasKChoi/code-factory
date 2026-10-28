# code-factory

- This is a private repo (`NicholasKChoi/code-factory`) with one maintainer.
- Work directly on `main`: commit there and push to `origin/main`. No feature branches or PRs.
- Stage with `git add -u` or explicit paths, never `git add -A`. The sandbox mounts `/dev/null`
  placeholders over dotfiles in the repo (`.bashrc`, `.gitconfig`, `.claude/settings.json`, ...), and
  `-A` fails on them.
- Check a changed script with `bash -n`, then run it in a scratch repo under `$TMPDIR` before
  committing.
- When a change alters a `REPO.md` field or section format, grep `agents/` and `commands/` for every
  reader of it and update them in the same commit.
- Add each change to `## Unreleased` in `CHANGELOG.md`.
- Refer to plugin files as `${CLAUDE_PLUGIN_ROOT}/...` in commands and agents, never by absolute path.
- Plugin fixes often start from a session in another repo. Transcripts live at
  `~/.claude/projects/<dir>/<session-id>.jsonl`; extract the user and assistant turns with a script
  instead of reading the raw file.
