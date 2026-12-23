# ENG-295 review 6

Branch `eng-295-port-init-state`, tip `5f00606f6ea18c887139e1591e97d0ac44a5ed63`, one commit on base
`origin/main` `5351180519d178bd78d64707de780835537982d9` (not stacked). Full review (first review of the
branch). Scratch: `worktrees/review-eng-295-port-init-state`.

## Blocking findings

1. `scripts/init-state.py:37-38` - correctness - `exclude_state_dir` opens `.git/info/exclude` in text
   mode (strict UTF-8), so an exclude file holding any non-UTF-8 byte raises `UnicodeDecodeError`. That is
   not an `OSError`, so the `except OSError` does not catch it, and the script dies with a traceback and
   exit 1 before it creates the state dir. The `.sh` it replaces (`grep -qxF` over bytes) creates the dir
   and appends the entry with exit 0. The design says a port never changes behavior. Reproduced with
   `/tmp/claude/review-ENG-295/probe.sh`: a fresh code repo, `printf 'caf\xe9.txt\n' > .git/info/exclude`,
   then `python3 scripts/init-state.py "$PWD/.claude/code-factory"` gives a traceback at line 38 and
   `py exit 1` with no `.claude` created. `bash init-state.sh` at the base on the same repo prints
   `created: ...` and exits 0, and the exclude ends `caf\351.txt\n/.claude/code-factory/\n`. The input
   can happen in production: `/code-factory:init` runs this on the owner's own repo, and the exclude file
   is the user's to fill (a Latin-1 file name pattern, for example). Direction: read and append in
   binary. Compute `entry` as bytes with `os.fsencode`, check it with
   `open(exclude, "rb")` and `f.read().split(b"\n")`, and append with `open(exclude, "ab")`. Add a case to
   `tests/acceptance/test_init_state.py`. It writes `b"caf\xe9.txt\n"` to the code repo's
   `.git/info/exclude`, asserts the entry `/.claude/code-factory/` is not in it yet, runs `init`, then
   asserts exit 0 and that the file's bytes equal `b"caf\xe9.txt\n/.claude/code-factory/\n"`. At the
   current tip it fails with exit 1 (the decode error at `init-state.py:38`). After the fix it passes, and
   it passes on the base `.sh` too.
   criterion: new: A code repo whose `.git/info/exclude` holds a byte that is not valid UTF-8 still gets its state dir created and the entry appended once, with exit 0, as the `.sh` does; a test fails under a port that reads the exclude file as UTF-8 text.
2. `scripts/init-state.py:16` - convention - the `quiet` parameter of `git()` is never passed. Every call
   uses the default, so the `stderr=subprocess.DEVNULL if quiet else None` branch can never run. This is
   dead code in a new helper, and a PR reviewer would flag it (common.md Code shape). Direction: drop the
   `quiet` parameter and pass `stderr=None` (or leave stderr out), so git's stderr always passes
   through as it does today.

## Acceptance criteria

1. pass. `tests/acceptance/models/init-state.json` loads, and it covers every Scope item 1 case: origin,
   local with and without origin, new with and without origin, exists, legacy worktree with and without
   the entry, the branch arg, a relative path, linked worktree, outside the repo, no-arg, and no-repo.
   `exits` is `[0, 1, 128]`. `origin.commit` `5351180` is the base tip, equal to `origin/main`. The `sh`
   run on the live `.sh` before the `.py` existed is taken from the implementer's record (23 OK). The
   branch has one commit, so history cannot show that run.
2. pass. In state `origin-branch`, both origin and the local repo hold the branch with different
   markers. Transition `origin` expects `cloned-origin` (marker `origin.txt`) and the `from origin` line,
   so skipping the origin check or swapping the order fails it. `local` and `local-no-origin` check the
   remote URL or that the remote was removed. `new` checks the `created:` line.
3. pass. `observe_dir` checks the `.gitignore` bytes exactly against `IGNORE`. The `again-*` transitions
   to `=` keep the exclude tuple at one entry. `linked-new` and `linked-sync` would fail under
   `--show-toplevel`. `created-outside` requires `exclude=()`.
4. pass. `sync-config` goes from `clone` (config `/cf-model/elsewhere`) to `clone-synced`.
   `legacy-lists` and `legacy-again` check the `worktree:` line and the exclude entry. A fall-through
   would hit the `exists:` branch, and the stdout pattern would fail.
5. pass. `no-arg` and `no-repo` run from `*` to `=` with exit 1 and 128 and their stderr patterns.
   `test_failed_clone_ends_with_gits_exit_status_and_no_cloned_line` checks exit 7, no `cloned:` line,
   and no state dir.
6. pass. The shebang is `#!/usr/bin/env python3`. The docstring names only `init-state.py`. The file mode
   is 100644, and the fixture runs it through `sys.executable`. `test_the_live_sh_is_gone_and_the_py_exists`
   covers the file swap. `models/init-state.json` exists for `missing_models`.
7. pass. `fixture.py:170` runs `scripts/init-state.py`. The diff of `test_init_state.py` changes only the
   `init` path and adds one test; no existing assertion changed.
8. pass. `EXEMPT` is keyed `init-state.py` and `allow.py`. `test_allow_coverage` passed in `commands.lint`
   (20 tests OK).
9. pass. `git grep init-state.sh` over `commands/ references/ agents/ pipelines/ docs/ templates/
   README.md` finds nothing. `commands/init.md:22` uses the `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/init-state.py"`
   form.
10. pass. The usage message names `init-state.py`. A grep of `scripts/ bot/ hooks/ tests/` found no
    reader of an `init-state.sh` message.
11. pass. The only pre-existing tests edited are the path change in `test_init_state.py`, the
    `_make_state` path in `fixture.py`, and the `EXEMPT` key, all allowed by Scope item 3.
    `commands.lint` passed, including `test_load_budget` (8 OK).
12. pass. See Invariants.

Criterion new (finding 1): fail at this tip.

## Invariants

- State upgrades are never skipped: holds. The `.gitignore` bytes, the `code-factory.repo` key, and the
  layout are unchanged. No template or `stateVersion` change is due. Migration 001's `resolve init-state`
  picks the `.py` (`test_state_clone_migration.py` covers both forms).
- Rules agree across agents: holds. `commands/init.md` is the only prompt that names the script, and
  every statement there names `.py`.
- Plugin paths stay portable: holds (`${CLAUDE_PLUGIN_ROOT}` kept).
- Merging stays gated: holds. The script runs only `git`.
- No owner answer is lost: not touched (no `bot/` change).

## Spec checklist

- Key surfaces: no CONTEXT.md surface changed.
- Out of scope: the ticket's Out of scope lists `docs/` because "no doc names the script". But
  `docs/guide.md:160` did name it, and criterion 9 requires the change. The implementer followed the
  criterion, which was the intent. Not a finding.
- No open question was answered with an invented constant.
- Naming: see finding 2.
- The state-layout item: holds, as above.
- `gh pr` item: none.
- Plugin paths: hold.

## Mutation record

`mutation-items.sh check <task checkout> 5351180 ENG-295-implementer-5.md` printed nothing beyond the
skip note for the model JSON, and exited 0. The hash `6d971fbd4af3c2d4` is current. I read the rows: each
listed item's failing line is its own assertion. Name claims of `test_init_state.py:62` (exit status: 70;
no `cloned:`: 71) and of `test_init_state_model.py:335`, `:339`, and `:346` have claim rows that point at
assertions that check them. The generated model tests are not diff items. Their claim rows (origin first,
order, exclude once, common-dir root, rewrite, no fall-through, exit codes) name breaks that are
plausible working alternatives (`--show-toplevel`, local tried first, always append).

## Lint

`commands.lint` exited 0: `bash -n`, `py_compile`, `test_allow_coverage`, `test_load_budget`, and
`migration-check.py`. shellcheck was absent locally and skipped by the command. No `.sh` was added.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section did not run.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no browser UI.

## Non-blocking notes

- `scripts/init-state.py:88`: `os.getcwd()` is the physical path, while the `.sh` used the logical
  `$PWD`. With a relative argument from a symlinked cwd, the `.py` now adds the exclude entry where the
  `.sh` did not. No production caller passes a relative path (`commands/init.md` and migration 001 pass
  absolute or realpath'd paths), so this is a note.
- `tests/acceptance/test_init_state.py:67`: the stub embeds `{real}` unquoted. Siblings quote it with
  `shlex.quote` (`fixture.py:41`). It breaks only on a git path with spaces.
- `scripts/init-state.py`: `git()` passes a negative return code (git killed by a signal) to `sys.exit`,
  which yields 256-N, where bash gave 128+N. This is an edge case that no caller branches on.
- Out of scope, already known: `scripts/migrate-state.sh:2` still says "older init-state.sh". The
  ticket leaves it to the `migrate-state` port.

## Coverage

Reviewed every file in the diff: `scripts/init-state.py`, `scripts/init-state.sh` (deleted, compared
line by line against the port), `scripts/code-repo.py`, `commands/init.md`, `docs/guide.md`,
`tests/acceptance/fixture.py`, `tests/acceptance/test_allow_coverage.py`,
`tests/acceptance/test_init_state.py`, `tests/acceptance/test_init_state_model.py`, and
`tests/acceptance/models/init-state.json`. Also read `tests/acceptance/modelcheck.py` (the ModelCase
runner and `missing_models`), `migrations/001-state-clone.sh`, `test_state_clone_migration.py`, and
`scripts/plugin.py` RENAMES. Siblings compared: `scripts/code-repo.py` and `scripts/state-version.py`
(usage and subprocess style), and `fixture.py:33` and `test_checkout.py:174` (git stubs). REPO.md Review
checklist: I applied Every diff, Engine prompts (`commands/init.md`), and Scripts. There is no
destructive step in the script. No REVIEW.md exists. I ran no acceptance tests, per the gate's rules.

## Required fixes

- [ ] scripts/init-state.py:37 - Read and append `.git/info/exclude` in binary: build `entry` with `os.fsencode`, check it with `open(exclude, "rb")` and `split(b"\n")`, and append with `open(exclude, "ab")`. Add a `tests/acceptance/test_init_state.py` case. It writes `b"caf\xe9.txt\n"` to the code repo's `.git/info/exclude`, asserts the entry is absent, runs `init`, then asserts exit 0 and that the file's bytes equal `b"caf\xe9.txt\n/.claude/code-factory/\n"`. It fails at the current tip (exit 1, UnicodeDecodeError at line 38).
  criterion: new: A code repo whose `.git/info/exclude` holds a byte that is not valid UTF-8 still gets its state dir created and the entry appended once, with exit 0, as the `.sh` does; a test fails under a port that reads the exclude file as UTF-8 text.
- [ ] scripts/init-state.py:16 - Drop the unused `quiet` parameter from `git()` and its `stderr=subprocess.DEVNULL if quiet else None` branch, so git's stderr always passes through.

## Verdict
verdict: REQUEST_CHANGES
tip: 5f00606f6ea18c887139e1591e97d0ac44a5ed63
text-only: no
