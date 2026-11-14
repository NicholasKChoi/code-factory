# ENG-001 spec gate 1

Verdict: NEEDS_SPEC

Read at origin/main (fetch of the state branch failed to update its local ref; irrelevant to code reads). Checked scripts/init-state.sh, locate.sh, code-repo.sh, graph.sh, templates/REPO.md and TASK-GRAPH.md, design/M1.md Harness sections, CLAUDE.md, .gitignore. Scope files exist as described; no `tests/` dir at base; no bot test depends on the change; Risk standard is right (test-only, no critical path); Invariants none is acceptable; Unverified assumptions none is acceptable (git and bash behavior is real, only gh is stubbed); On merge format is valid.

## Gaps

1. Acceptance criteria (layout) - "a `factory` that is a clone with `code-factory.repo` pointing at `code`" is false for the default world. The origin has no state branch, so `init-state.sh` takes the `git init -q -b code-factory-state` path, not a clone. An implementer would either fail the assertion or add a state branch to origin, which changes what `Scratch()` means for the init-state tests. Fix: "`factory` is a git repo on branch `code-factory-state`, `origin` set to the bare origin, `code-factory.repo` set to `code`." Also drop "state clone" wording in the Context paragraph or say it is a repo that may become a clone.

2. Scope 1 / criteria (`run` env semantics) - `run(env=...)` is unspecified in both ticket and design: merged over `Scratch.env` or replacing it. The locate test "CODE_FACTORY_DIR wins" and the isolation test depend on it, and a replace would drop `PATH`/gitconfig isolation. Fix: state "per-call `env` is merged over `Scratch.env`".

3. Acceptance criteria (isolation test) - "a test sets the four vars in the parent process and shows a script run through `Scratch.run` does not see them" does not say how the script shows them (which script prints env), nor that the vars must be set before `Scratch()` is constructed, since `env` is built from `os.environ`. Fix: name the observable ("`locate.sh` prints the default dir rather than the parent's `CODE_FACTORY_DIR`; `run.sh`/`bash -c` printing the other three is empty") and require setting them via `mock.patch.dict(os.environ)` before construction, restored afterward.

4. Acceptance criterion 1 - "writes nothing under the real `~/.local/state`, the real repo's `.git`, or the network" has no observable a test or reviewer can confirm. Fix: replace with a test that `Scratch.env` has `XDG_STATE_HOME`, `GIT_CONFIG_GLOBAL`, `TMPDIR` under `root` and `GIT_CONFIG_NOSYSTEM=1`, and that a `git config --global user.name` run through `Scratch.run` reads the scratch gitconfig. Keep the exit-0 clause.

5. Acceptance criteria (locate legacy case) - the legacy-dir rule needs `<code>/.claude/code-factory/.git` absent, which a default `with_state=True` Scratch contradicts, and the ticket does not say whether `test_locate.py` uses `with_state=False` or removes the clone. The legacy path is `<root>/code-factory` (parent of `code`, name `code` + `-factory`). Fix: say `test_locate.py` builds each case on `with_state=False` or removes the state `.git`, and that the legacy dir needs a `.git` entry. Also the `stateDir` relative case needs the `.claude/code-factory.json` file written into `code`; state that the expected path is `<code>/<stateDir>`.

6. Scope 5 / Docs - tests running under `python3 -m unittest` and `py_compile` write `tests/acceptance/__pycache__/`, and `.gitignore` (only `.claude-plugin/types/`) has no `__pycache__` entry (git status shows existing untracked `bot/__pycache__`). The implementer has no instruction, and `git add -u` would not stage it but `lint` leaves clutter. Fix: add `__pycache__/` to `.gitignore` in Scope, or say explicitly it is left alone.

## Notes

- Criterion for `legacy_worktree`: "`.git` is a file" is a fine observable; note `git worktree add` writes under `<code>/.git/worktrees`, which M1.3 asserts absent only for the checkout script, so no conflict, but the migration ticket relies on this.
- `CLAUDE.md` edit: the exact line is "Check a changed script with `bash -n`, then run it in a scratch repo under `$TMPDIR` before committing." Quote it so the implementer edits the right bullet.
- Design Harness coverage says "legacy `<root>/code-factory`"; ticket says `<repo-parent>/<repo-name>-factory`. Same path, but use one form.
- The init-state "worktree" case needs a state dir whose `.git` is a file; say it is made with `git worktree add` or by writing a `.git` file, so the implementer does not pick an unrealistic setup.
