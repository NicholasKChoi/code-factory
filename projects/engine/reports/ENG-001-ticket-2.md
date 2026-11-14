# ENG-001 ticket 2 (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-001-acceptance-harness-fixture.md

All six spec-gate gaps folded in; ticket-lint passes.

1. Layout: factory is a git repo on `code-factory-state` with origin set and `code-factory.repo` set, not a clone. Context wording fixed.
2. `run(env=)` is merged over `Scratch.env`. Added to Scope and a criterion.
3. Isolation test: `mock.patch.dict(os.environ)` before `Scratch()`; `locate.sh` prints the default dir; `bash -c` shows the other three empty.
4. Criterion 1 now asserts `XDG_STATE_HOME`, `GIT_CONFIG_GLOBAL`, `TMPDIR` under root, `GIT_CONFIG_NOSYSTEM=1`, and the scratch gitconfig is read.
5. locate tests use `with_state=False`. Legacy dir is `<root>/code-factory` and needs a `.git`. The relative `stateDir` case writes `.claude/code-factory.json` and expects `<code>/<stateDir>`.
6. `.gitignore` gains `__pycache__/` (Scope item and criterion). The CLAUDE.md bullet is quoted. The init-state worktree case uses `git worktree add`.

No open questions. No overlap found. No diagram (single component).
