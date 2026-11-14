# ENG-001 spec gate 2

Verdict: NEEDS_SPEC

Read at origin/main after `git fetch origin`. Checked init-state.sh, locate.sh, code-repo.sh, run.sh, templates/TASK-GRAPH.md, .gitignore, CLAUDE.md, CHANGELOG.md, INVARIANTS.md, design/M1.md (Harness, Isolated env, Harness coverage, REPO.md). All six gate-1 gaps are closed (factory is init not clone, env merge, isolation observables, locate legacy setup, `__pycache__`, quoted CLAUDE.md bullet). No `tests/` at base, no bot test depends on the change, Risk standard, Unverified assumptions none, On merge format all fine.

## Gaps

1. Acceptance criteria (isolation tests) - the observables cannot be produced as written. The design says `Scratch.run(path, *args)` runs `bash <path> *args` with `path` relative to `PLUGIN_ROOT`. The criteria ask for "a `bash -c` printing the other three vars through `Scratch.run`", for `git config --global user.name` "run through `Scratch.run`", and for the `gh` stub's stdout and exit code. None of these is a plugin script, so the implementer must guess: extend `run` to take arbitrary commands (changes the contract), call `subprocess` directly with `Scratch.env` (then it does not test `run`), or go through a script. Proposed fix: say they go through `Scratch.run("scripts/run.sh", <dir>, "<command string>")` (run.sh evals the command with `bash -c` after reading `shellSetup`, and exists at base). Use that for the three empty vars, `git config --global user.name`, and `gh`; use `Scratch.git` only if the ticket wants that method covered.

2. Scope 3 vs criteria (locate case setup) - "Each case is built on `with_state=False` (or removes the state `.git`)" contradicts the "run from inside the state dir resolves to the same dir as from the repo root" case. `code-repo.sh` resolves a path inside the state dir only through the `code-factory.repo` config of the state clone, so that case needs a state repo (`with_state=True`, or `init-state.sh` run in the test). Proposed fix: "every case except the inside-the-state-dir one uses `with_state=False`; that one uses `with_state=True`, where the default has `.git`, so both runs print `<code>/.claude/code-factory`."

3. Invariants field - `none`, but the ticket's tests pin `scripts/init-state.sh`, which is under the "State upgrades are never skipped" `Paths:` (`scripts/init-state.sh`, `templates/**`), and `scripts/**` is under "Merging stays gated". The ticket changes neither file, so no criterion contradicts them, but the field is meant to name adjacent entries. Proposed fix: list "State upgrades are never skipped (adjacent: tests pin init-state.sh behavior, no change to it)" or state in the field that the ticket changes no listed path.

## Notes

- The fixture creates `<root>/tmp` and `<root>/bin` (TMPDIR and PATH point at them); the ticket does not say so. Implementer will infer it; one clause would remove the guess.
- Per the design, `ScratchCase.setUp` for `with_state=False` leaves `factory` and `project` unset or pointing at absent paths; `legacy_worktree` and `add_row` need `with_state=True`. Consider saying they raise or are unused when `with_state=False`.
- `legacy_worktree(branch)` path shape (`<factory>/<worktreeRoot>/<branch>`) is a guess for slash branches; the criterion only pins "under the root, `.git` is a file", which is fine.
- `commands.lint` after `On merge` still has the `for f in scripts/*.sh migrations/*.sh` loop, which the criterion matches; fine.
