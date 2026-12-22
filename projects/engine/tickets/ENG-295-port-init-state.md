# ENG-295: Port init-state.sh to init-state.py

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: standard
- **Invariants**: No owner answer is lost (Paths bot/**; the search of `bot/` for a reader of the script or its output found none, and no bot code changes); State upgrades are never skipped (Paths include `scripts/init-state.sh` and `scripts/init-state.py`; the port keeps the state dir layout, the `.gitignore` content, and the `code-factory.repo` config key byte for byte, so no migration or stateVersion bump is due); Rules agree across agents (the init command's call line and mentions change in `commands/`); Plugin paths stay portable (the call line keeps `${CLAUDE_PLUGIN_ROOT}`); Merging stays gated (Paths include `scripts/**`; the script runs only `git`, never `gh`, and opens no PR)
- **Unverified assumptions**: `git ls-remote --exit-code --heads origin <branch>` exits non-zero when the branch is absent or the remote is unreachable, and `git clone -q --single-branch -b <branch> <url-or-path> <dir>` behaves the same when run from Python `subprocess` as from bash (the model runs both impls against a real bare origin, so a real git is exercised); `git rev-parse --path-format=absolute --git-common-dir` needs git 2.31 or later (the `.sh` already relies on it); a shell or prompt caller finds `python3` on its `PATH` (the design's calling convention)
- **LOC estimate**: 50 (`scripts/init-state.py` about 50 lines of logic; call-line, comment, and test-path edits excluded; the model and its test excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268, ENG-269
- **On merge**: none
- **Source**: M7.1, M7.2, M7.6; `design/M7.md` Behavior rules "port of `<name>`" and "Name in messages", Contracts "Script names in other scripts' output", the `test_allow_coverage.py` `EXEMPT` rule, and the owner's answer that a message naming a script changes to the `.py` name; `plans/M7.md` row AE and the port recipe

## Context

`scripts/init-state.sh` creates or attaches the factory state dir: a standalone single-branch clone of the orphan state branch, cloned from origin, or from the local branch, or created new, with the code repo recorded in the clone's `code-factory.repo` config and the dir added to `.git/info/exclude`. It is a leaf of the call graph: `commands/init.md` calls it, migration 001 reaches it through the resolver that ENG-267 adds, and `tests/acceptance/fixture.py` builds every scratch state clone through it, so a behavior change here changes every acceptance test's setup. Risk is `standard`: the script is not a `criticalPaths` entry and no strong-model trigger applies, but it sits under the "State upgrades are never skipped" invariant, which this port honors by changing no state layout.

## Scope

Follow the milestone design's port recipe in its order: model and model test first (passing on the live `.sh`), then the `.py`, then every caller, then delete the `.sh`. Names are the design's: `ModelCase`, `load_model`, `tests/acceptance/models/<name>.json`. ENG-269's end state is used: `scripts/code-repo.py` exists, and `scripts/init-state.sh`'s header already names it.

1. **Model** (both files new). `tests/acceptance/models/init-state.json` (`kind` `one-shot`, `origin.path` `scripts/init-state.sh`, `origin.commit` the PR's base tip) and `tests/acceptance/test_init_state_model.py`, a `ModelCase` subclass. The model records the `.sh` behavior as it is; state and input ids are the implementer's. Cases it must cover (the state predicates read what the script left on disk and in git config, so a state is told apart from another):
   - the state dir does not exist and origin holds the state branch: clone from origin, stdout starts `cloned: <dir> (<branch> from origin)`, the clone's `code-factory.repo` config is the code repo root, exit 0;
   - the state dir does not exist, origin does not hold the branch, and a local branch of that name exists: clone from the local branch, stdout names `from the local branch`, the clone's `origin` URL is the code repo's origin URL (or the remote is removed when the code repo has no origin), exit 0;
   - neither exists: a new repo on the branch, stdout starts `created: <dir> (<branch>, new)`, `.gitignore` holds exactly `worktrees/`, `scratch/`, `scratch-*/` (one per line), a `projects/` dir exists, and with an origin the remote and the branch's upstream tracking config are set, exit 0;
   - the state dir already holds a clone (`.git` is a dir): `exists: <dir>`, the `code-factory.repo` config is rewritten to the code repo root, no other change, exit 0;
   - the state dir is a legacy worktree (`.git` is a file): `worktree: <dir> (run <migrate-state script> to convert it to a clone)`, nothing else changes except that a state dir inside the code repo still gets its `.git/info/exclude` entry (added once, before the `worktree:` line, as the `.sh` does), exit 0;
   - the optional second argument names the branch (the default is `code-factory-state`); a relative first argument is taken relative to the current directory;
   - a state dir inside the code repo adds `/<relative path>/` to the code repo's `.git/info/exclude` exactly once across reruns, in the fresh, `exists:`, and `worktree:` (legacy worktree state dir inside the repo) cases alike; a state dir outside the repo adds nothing; run from a linked worktree of the code repo, the repo root is the main checkout's (the parent of the git common dir) and the exclude file is the common dir's;
   - no argument exits 1 with a message on stderr naming the script; run outside any git repo exits 128 with git's `fatal:` text on stderr and creates nothing. Both are what the `.sh` does today (bash's unbound-variable error and `set -e` on the failed `git rev-parse`); the port keeps the exit codes, and the model's stderr patterns for them match both impls (a pattern on `{script}` and the case's key words, not bash's exact sentence);
   - `exits` is every code the cases above use (`0`, `1`, `128`); the header documents none.
   The `worktree:` line names the migrate-state script (see item 3's messages rule); the model's pattern for it accepts whichever `migrate-state` file exists at the base the implementer starts from.
2. **Port** (new file). `scripts/init-state.py`: `#!/usr/bin/env python3`, stdlib only, the module docstring is the old header with the script's own `init-state.sh` changed to `init-state.py` (the usage line included, and the header's mention of `code-repo.py` as ENG-269 left it). Arguments, stdout lines, exit codes, the clone commands (`git clone -q --single-branch -b <branch>` from origin's URL, or from the code repo's git common dir), the `.gitignore` bytes, the config keys, and the `.git/info/exclude` idempotence stay as the model records. Git's own stderr passes through, and a failed git command ends the script with that command's exit status, as `set -e` did.
3. **Callers and mentions.**
   - `commands/init.md`: the call line becomes `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/init-state.py" "$FACTORY_DIR"` (keeping the Plugin path form), and the two prose mentions (`init-state.sh` adds the dir to `.git/info/exclude`; `init-state.sh` printed `worktree:`) name `init-state.py`. Rule: every statement in `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, `templates/`, and `README.md` that names the script changes; the search found only `commands/init.md`.
   - `commands/upgrade.md`'s allow-rule check list: if it holds a line naming `init-state.sh` at the base, it becomes `init-state.py`; the search found none today (the script is exempt from the allow rules), so this is a rule for whatever ENG-267 and ENG-268 add before this lands.
   - Other scripts' mentions of the old name, as a rule: comments, docstrings, and messages that name `init-state.sh` change to `init-state.py`. Found: `scripts/code-repo.py`'s docstring (the port of `code-repo.sh` carries the header's "init-state.sh and checkout.sh record the code repo" sentence). the `migrate-state` script's header ("older init-state.sh") also names it, but that file is a `criticalPaths` entry and its port replaces it whole, so it stays out of this ticket and the `migrate-state` port changes that line. Per the owner's answer a message that names the script changes to the `.py` name; a search of `scripts/`, `bot/`, `hooks/`, and `tests/` for a parser of an `init-state.sh` message found none (the script's output is read only for its `worktree:` prefix, in `commands/init.md`, and by `fixture.py` not at all), and the implementer repeats the search before the change and makes every reader it finds accept both names.
   - Messages naming other scripts: the `worktree:` line names `migrate-state.sh` today, and `migrate-state` is not ported here and its file is not edited. It keeps naming `migrate-state.sh` while that file exists at the base, and names `migrate-state.py` when the base has no `migrate-state.sh` (the port of `migrate-state` landed first and left this line to the second lander). Either way the model's pattern and a test pin the line the base calls for.
   - Tests, as a rule: every test that names `init-state.sh` as a file (a path to run, a copy into a fake plugin dir, a stub, expected text) changes to the `.py`, keeping its assertions. Found, as examples: `tests/acceptance/test_init_state.py` (its `init` helper's script path), `tests/acceptance/fixture.py` (`Scratch._make_state`, which runs the script for every scratch state clone and every `_Template`; it goes through `Scratch.run`'s extension dispatch from ENG-264), `tests/acceptance/test_allow_coverage.py` (`EXEMPT` key `init-state.sh` becomes `init-state.py`; the exemption text stays; the synthetic call-line strings inside its lint tests are inputs to the linter and stay as they are). The plugin-wide coverage test over the real tree must stay green: the key must match the extension that exists, so the test reports no stale entry.
   - Python, bot, and hook callers: none name the script (the search found no hit in `scripts/*.py`, `bot/`, `hooks/`); migration 001 is resolved at run time by ENG-267's resolver, and migrations stay frozen.
4. **Delete** `scripts/init-state.sh`. The `allow` table needs no edit (the script is exempt from the allow rules by design, and ENG-267's `.py`-always rule never names it).

**Out of scope:** the `migrate-state` script (any edit, including its header comment); `migrations/*.sh` and `migrations/*.md` (frozen; migration 001 reaches the script through the resolver ENG-267 adds); the `allow` table; porting `migrate-state` (a separate ticket); any change to the state layout, the template, or the `stateVersion`; `docs/` (no doc names the script).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] The model passes for the `sh` impl on the live `.sh` before the `.py` is added, and for both impls after; it loads without `ModelError`, covers each case in Scope item 1, and `origin.commit` is the PR's base tip.
- [ ] A new state dir with an origin that holds the state branch is cloned from origin, one without it but with a local branch of that name is cloned from the local branch, and one with neither is created new; each prints its own distinct first stdout line and leaves a clone whose `code-factory.repo` config is the code repo root. A test fails if the origin check is skipped (a local-branch or new clone made when origin holds the branch) or the branches are tried in a different order. At the base these cases already hold for the `.sh`; the model proves the `.py` keeps them.
- [ ] The new state dir's `.gitignore` holds exactly the three lines `worktrees/`, `scratch/`, `scratch-*/`, and a state dir inside the code repo is added to `.git/info/exclude` once however many times the script runs; run from a linked worktree it writes the main checkout's exclude file, and a state dir outside the repo adds no entry. A test fails under a port that appends the entry on every run or that resolves the root from the current directory instead of the git common dir.
- [ ] A rerun on an existing clone prints `exists:` and rewrites `code-factory.repo` to the current code repo root (a clone whose config held another path ends with the right one); a legacy worktree prints `worktree:` and changes nothing else, except that a worktree state dir inside the repo still gets the `.git/info/exclude` entry once (it is written before the `.git` check). A test fails if the rerun skips the config rewrite, if the worktree case falls through to the clone, or if the worktree case skips the exclude entry. (respec 1)
- [ ] No argument exits 1 with a message naming the script on stderr and creates nothing; a run outside any git repo exits 128 with git's `fatal:` on stderr and creates nothing; a failed clone ends the script with git's exit status and no `cloned:` line. (The `.sh` does all three, so a model written on it holds.)
- [ ] `scripts/init-state.py` starts with `#!/usr/bin/env python3`; its docstring names `init-state.py` and no `init-state.sh`; `python3 scripts/init-state.py <dir>` succeeds without the exec bit. The missing-model check from ENG-264 passes with `scripts/init-state.sh` gone (it requires `models/init-state.json` then), and a test asserts `scripts/init-state.sh` does not exist while `scripts/init-state.py` does.
- [ ] Every scratch state clone the acceptance fixture builds goes through `scripts/init-state.py` (a test or the suite's own setup fails when `fixture.py` still runs the `.sh`, which no longer exists), and the existing `tests/acceptance/test_init_state.py` cases pass against the `.py` with their assertions unchanged.
- [ ] `test_allow_coverage.py`'s `EXEMPT` is keyed `init-state.py` and `allow.<ext>`, no entry is stale, and every prompt call is allowed or exempt, including `commands/init.md`'s `python3 ... init-state.py` call.
- [ ] No statement in `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, `templates/`, or `README.md` names `init-state.sh`, and the init command's call line uses the `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/init-state.py"` form. (review-checked text)
- [ ] No message `init-state.py` prints names `init-state.sh` (the model's `{script}` patterns, run against the `.py`, fail otherwise); any reader of such a message that exists accepts both names.
- [ ] Every other pre-existing test keeps its assertions; the edits are the file-name and call-line changes in Scope item 3. `test_load_budget.py`, `test_allow_coverage.py`, and `commands.lint` pass.
- [ ] A code repo whose `.git/info/exclude` holds a byte that is not valid UTF-8 still gets its state dir created and the entry appended once, with exit 0, as the `.sh` does; a test fails under a port that reads the exclude file as UTF-8 text. (rework 1)
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-22

- Underspecified: the legacy-worktree case said "changes nothing", but the script writes the exclude entry before the `.git` check.
- Changed: Scope item 1 (worktree and exclude bullets) and criterion 4 (respec 1) state the exclude entry is still added once; stray space in criterion 12 fixed.
- No branch work exists yet.

## Rework 1 - 2026-12-22 (review)
Source: reports/ENG-295-review-6.md; passed tips: none; bounced tip: 5f00606f6ea18c887139e1591e97d0ac44a5ed63

### Required fixes
- [ ] scripts/init-state.py:37 - Read and append `.git/info/exclude` in binary: build `entry` with `os.fsencode`, check it with `open(exclude, "rb")` and `split(b"\n")`, and append with `open(exclude, "ab")`. Add a `tests/acceptance/test_init_state.py` case. It writes `b"caf\xe9.txt\n"` to the code repo's `.git/info/exclude`, asserts the entry is absent, runs `init`, then asserts exit 0 and that the file's bytes equal `b"caf\xe9.txt\n/.claude/code-factory/\n"`. It fails at the current tip (exit 1, UnicodeDecodeError at line 38).
  criterion: new: A code repo whose `.git/info/exclude` holds a byte that is not valid UTF-8 still gets its state dir created and the entry appended once, with exit 0, as the `.sh` does; a test fails under a port that reads the exclude file as UTF-8 text.
- [ ] scripts/init-state.py:16 - Drop the unused `quiet` parameter from `git()` and its `stderr=subprocess.DEVNULL if quiet else None` branch, so git's stderr always passes through.
