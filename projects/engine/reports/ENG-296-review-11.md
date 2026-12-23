# ENG-296 review 11

- Branch `eng-296-port-migrate-state`, tip ab88ff18a50b4189e3cd14b6a846df0fdc304429, base `origin/main` 5351180519d178bd78d64707de780835537982d9 (merge-base). This is a first review, so the whole branch was reviewed (not delta mode).
- Scratch: `worktrees/review-eng-296-port-migrate-state`, removed after this report was written.
- Diff: `scripts/migrate-state.py` (new), `scripts/migrate-state.sh` (deleted), `scripts/init-state.sh` (1 line), `tests/acceptance/models/migrate-state.json` (new), `tests/acceptance/test_migrate_state_model.py` (new), `tests/acceptance/test_migrate_state.py` (new), `tests/acceptance/test_state_clone_migration.py` (`FakePlugin.run` gets `env=None`).

## Blocking findings

None.

## Acceptance criteria

1. Model loads, passes on `sh` before the `.py` exists and on both impls after, covers Scope item 1, `exits` has no `3`, `origin.commit` is the base tip: **pass**. `exits` is `[0, 1, 128]`. `origin.commit` 5351180 equals the merge-base. Commit 533841b adds only the model and its test, ahead of the `.py` in 3f05af2, which follows the recipe order. The states and transitions cover each Scope item 1 case:
   - not a worktree (`no-git`, the three clone states, a rerun);
   - origin with tracking, `code-factory.repo`, the admin dir gone, and files intact including `worktrees/`;
   - no origin;
   - the `removed:` and `cleanup:` output;
   - a relative argument;
   - detached HEAD and no argument;
   - no `.migrate.*` left (`intact()`).

   I did not run the model test (review runs no acceptance tests). Green on both impls rests on the implementer's run record.
2. Conversion with and without origin: **pass**. The model's `is_clone` checks the origin url against `s.origin`, the tracking config, `code-factory.repo`, the admin dir, and the files. `test_migrate_state.py:133` checks the origin url after conversion.
3. Code repo survives with a second worktree: **pass** (`test_migrate_state.py:247-260`, with breaks recorded for rmtree of `.git/worktrees`, the common dir, and `refs/heads`).
4. Output and exit, including the `cleanup:` line under 0555 and `not a worktree:` on a clone or rerun: **pass** (`test_migrate_state.py:214-228`, model transitions `convert-pinned-*`, `clone-*`, `no-git-*`).
5. A relative argument is joined verbatim, with `..` and symlinks kept: **pass** (`test_migrate_state.py:230-245`; the rows reject `abspath` and `realpath`). I checked by hand that bash 5 keeps an imported absolute `PWD` verbatim (`env PWD=/tmp/../tmp bash -c 'echo $PWD'` prints `/tmp/../tmp`), which matches `absolute()`.
6. Fail closed: **pass**. The 5-row stub-git table is at `test_migrate_state.py:104-124`. Each row checks a non-zero exit, empty stdout, the original `.git`, no `.migrate.*`, and the admin dir still present. The detached HEAD case is in the model. The failing fetch is at `:126-133`, which also asserts that fetch was called.
7. Exit 3 via the mount table and via in-process EBUSY: **pass**.
   - `:137-151`: plain dir, a dir with a space, and the script run through a symlink, with no git call recorded.
   - `:153-167`: negative rows for a longer path, the dir itself, a trailing space, and field 4.
   - `:171-188`: the in-process unlink patch.
8. The mount lookup's default and named table: **pass** (`:190-210`).
9. Migration 001 end to end through the `.py`, plus the exit-3 stop: **pass** (`:268-290`).
10. `.sh` gone, `.py` present, shebang, docstring, no exec bit: **pass** (`:293-302`). For the missing-model check of ENG-264 (`test_modelcheck`), I rely on the implementer's run record. `BASE_NAMES` lists `migrate-state` and the model exists.
11. The init-state `worktree:` line names `.py`: **pass** (`:262-265`, `scripts/init-state.sh:23`). The only reader is `commands/init.md:30` ("printed `worktree:`"), which matches on the prefix, so it accepts both forms.
12. No `migrate-state.sh` in commands/references/agents/pipelines/docs/templates/readme: **pass**. `git grep migrate-state` at the tip finds only `migrations/001-state-clone.sh` (no extension), `scripts/init-state.sh:23` (`.py`), the `.py` itself, `modelcheck.py`, the model, and the tests.
13. Pre-existing tests keep their assertions, and the lint and prompt tests pass: **pass**. The only pre-existing edit is `FakePlugin.run(..., env=None)`, which the ticket allows, and no assertion changed. I ran `commands.lint` and it exited 0. That run includes `test_allow_coverage.py` (20 OK), `test_load_budget.py` (8 OK), shellcheck, and `migration-check.py`.
14. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- **Rules agree across agents**: holds. No prompt changed, and the one prompt reader of the `worktree:` line matches on the prefix.
- **State upgrades are never skipped** (`scripts/*state*.py`, `scripts/init-state.sh`): holds. No REPO.md field, state file format, or layout changed. The port keeps the arguments, outputs, and exit codes, plus the one test-only env seam the ticket allows.
- **Merging stays gated**: holds. There is no `gh` call.
- **Plugin paths stay portable**: holds. No prompt line was added.
- **No owner answer is lost**: holds. `bot/` is untouched.

## Contract and port fidelity

I traced `migrate-state.py` against the base `migrate-state.sh` line by line. They agree on each point below:

- **Argument handling**: absolute or `$PWD`-joined.
- **Order of checks**: the `-f .git` check runs before the mount check, and the mount check runs before any git call (`main` :114-118).
- **Reading the mount table**: field 5, `\040` decoded, a whole-field match, and an unreadable table means no mount.
- **Pre-move git calls**: rev-parse and symbolic-ref go through `git_out` and raise on failure, so they fail closed with git's exit code, as under `set -e`. The url lookup tolerates a missing origin, like the base's `|| true`.
- **Temp dir cleanup**: a `.migrate.*` temp dir is removed in `finally`, the equivalent of the EXIT trap.
- **Before the unlink**: clone, set-url or remove, and the two config calls all raise.
- **Unlink failure**: any `OSError` prints the normal-shell lines and exits 3.
- **Move failure**: exit 1.
- **After the move**: `reset` and `config` fail closed, fetch is lenient and quiet, then `migrated:` is printed, then `status --short` (stdout is flushed before each git subprocess, so line order holds).
- **Admin dir**: removed with `rmtree(ignore_errors)` and then checked with `exists`, equivalent to `rm -rf ... && [[ ! -e ]]`.
- **Rerun line**: `python3 '<realpath(__file__)>' '<dir>'`.

Other contract points:

- The docstring is the old header with `.sh` changed to `.py`. "(older init-state.sh)" is correct, because `scripts/init-state.py` does not exist at the tip. The one added line documents the test-only seam.
- Each sentence in the Doc claims list matches the code it cites.
- Messages name the `.py` (`usage: migrate-state.py`, `migrate-state.py: <error>`), per the design's "Name in messages".
- Nothing is in scope that should not be: `migrations/` and the allow table are untouched, there is no new argument, and the only new env var is the seam. No invented constants.

## Mutation record

`mutation-items.sh check <task checkout> origin/main reports/ENG-296-implementer-10.md` exited 0. It printed only `skipped tests/acceptance/models/migrate-state.json: unrecognized test file kind`, so every item has a row and the hash is current. No acceptance-test report of ENG-296 exists, so I passed no `--skip-hash` or `--skip-item`.

I read the claim rows for each test name (`:104`, `:126`, `:137`, `:153`, `:171`, `:190`, `:214`, `:230`, `:247`, `:262`, `:278`, `:285`, `:294`). Each claim has a row, and each failing line is an assertion that checks that claim. Stated choices have a rejected-alternative break:

- prefix match and any-field match;
- `abspath` and `realpath`;
- the mount check after the git calls;
- `bash` in the rerun line;
- rmtree of `.git/worktrees` and of the common dir.

The record was made at the reviewed tip ab88ff1, so no break predates a later code change. The model test has no items: its predicates return booleans and `ModelCase` asserts.

## Linter

`commands.lint` exited 0, with shellcheck present. No findings.

## Review bot

`REPO.md` has no `reviewBot` block, so I skipped this section.

## Conventions

The diff follows nearby code in each area I compared:

- **Port shape**: matches `scripts/simplify-proof.py:89-116` and `scripts/migration-check.py:63-72`: `main(argv)` returns the status under a `__main__` guard, with `sys.exit(main(sys.argv[1:]))`.
- **Tests**: follow the exemplar `tests/acceptance/test_lock.py` (a ScratchCase with table rows and `subTest`).
- **Shared helper**: `FakePlugin` is imported rather than rewritten.
- **Repeated blocks**: none. Repeated setup sits in `MigrateCase` helpers (`make_worktree`, `git_stub`, `mount_table`, `assert_unchanged`, `converted`).
- **Hygiene**: no ticket ids or factory pointers in code, tests, or commit messages.

## Review checklist (REPO.md)

- **Every diff**: no REPO.md field or format change, and no state format change. No prompts are touched, and nothing names a plugin file by path.
- **Scripts**:
  - The usage header matches the parsing (one argument, exit 3 documented).
  - Every git call runs with `-C <state_dir>`, `-C <clone>`, or `-C <common_dir>`. Each value comes from rev-parse, which fails closed, so no call can act on the wrong repo.
  - Nothing runs under systemd.
  - No staging.
  - Destructive steps: the `.git` unlink is decided by five raising git calls plus the git_out calls. The admin-dir rmtree is decided by `rev-parse --git-dir` (raising), and its target is the worktree admin dir, never the common dir. No `|| true` was added beyond the base's url lookup and fetch.

## Non-blocking notes

- `scripts/migrate-state.py:90-94`: if the move fails after the old `.git` was unlinked, `<dir>` is left with no `.git` (exit 1). This is the base's behavior (`mv` under `set -e`), and the implementer reported it as out of scope. It is worth a BACKLOG item to restore the recorded `.git` file content on that path.
- `scripts/migrate-state.py:135-136`: a git child killed by a signal gives a negative `returncode`, so the script exits `256 - n` where bash would exit `128 + n`. This is only reachable by killing git mid-run; no caller branches on it.
- The tests that make `.git/worktrees` mode 0555 (the model's `worktree-pinned` and `test_migrate_state.py:217`) assume a non-root runner. CI is non-root. Run as root, they fail loudly, not silently.

## Coverage

- Reviewed in full: all 7 changed files, the base `scripts/migrate-state.sh`, `migrations/001-state-clone.sh`, `tests/acceptance/fixture.py` (`Scratch.run`, `env`), `tests/acceptance/modelcheck.py` `BASE_NAMES`, `commands/init.md:25-33`, and the `design/M7.md` Contracts and Behavior rules.
- Not run, per my role: the model test, `test_migrate_state.py`, `test_modelcheck.py`. Their passing rests on the implementer's record.
- No UI and no `commands.preview`, so no UI inspection.
- LSP was not available.

## Verdict
verdict: APPROVE
tip: ab88ff18a50b4189e3cd14b6a846df0fdc304429
