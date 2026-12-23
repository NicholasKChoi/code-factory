# ENG-296 implementer report

- Ticket: `tickets/ENG-296-port-migrate-state.md` (first pass, no Rework sections)
- Branch: `eng-296-port-migrate-state`, base `origin/main` 5351180519d178bd78d64707de780835537982d9
- Tip: ab88ff18a50b4189e3cd14b6a846df0fdc304429
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-296-port-migrate-state`

Commits, in the port recipe's order:
1. 533841b: the model and its test (written and run green on the live `.sh` before any `.py` existed; the `sh` impl ran the live file then).
2. 3f05af2: `scripts/migrate-state.py`, the callers and text, the plain tests, and the deletion of `scripts/migrate-state.sh`.
3. ab88ff1: the code-repo survival checks are now assertions (they had been bare `git` calls).

## Files touched

- `scripts/migrate-state.py` (new): the port. Stdlib only, no exec bit. Exposes `is_mount_point(path, env)`, which takes an environment mapping, and `main(argv, env)`, which returns the exit status. Importable, because the run is guarded by `__name__ == "__main__"`.
- `scripts/migrate-state.sh` (deleted).
- `scripts/init-state.sh`: the `worktree:` line now names `migrate-state.py`.
- `tests/acceptance/models/migrate-state.json` (new): the model. 8 states, 3 inputs, 17 transitions, `exits` `[0, 1, 128]`, and `origin.commit` set to the base tip 5351180519d178bd78d64707de780835537982d9.
- `tests/acceptance/test_migrate_state_model.py` (new): the `ModelCase` subclass `MigrateStateModel`.
- `tests/acceptance/test_migrate_state.py` (new): the plain tests for the criteria the model does not pin.
- `tests/acceptance/test_state_clone_migration.py`: `FakePlugin.run` takes `env=None` and passes it to `subprocess.run`, so it can be reused. No assertion changed.

## Tests run

- `test_migrate_state_model`: 34 tests (17 transitions x `sh` and `py`) pass. The `sh` impl runs the archive at the base tip, since the live `.sh` is gone. Before the `.py` and the deletion, the `sh` impl had passed on the live `.sh`. Invariants encoded:
  - A `.git` that is not a file (no `.git`, or a clone) prints `not a worktree: <dir>`, exits 0, and changes nothing. This covers the three clone states, including a rerun after a conversion.
  - A worktree whose code repo has an origin becomes `clone-tracking`: `.git` is a dir, the origin URL is the code repo's origin, `branch.code-factory-state.remote/merge` are set, `code-factory.repo` is the code checkout, the admin dir is gone, the tracked edit, the untracked file and `worktrees/x/file.txt` are intact, and no `.migrate.*` is left.
  - With no origin the result is `clone-local` (no remote).
  - With `.git/worktrees` at mode 0555 the result is `clone-admin-left`, and the output ends with the `cleanup:` line.
  - The output is the `migrated:` line, then the `git status --short` lines, then `removed:` or `cleanup:`.
  - A relative `../state` is named `<code>/../state`.
  - A detached HEAD exits 128 with no stdout and nothing changed.
  - No argument exits 1 with one stderr line and nothing on stdout.
- `test_migrate_state`: 13 tests pass:
  - fail closed per pre-move git call (5 rows);
  - a failed fetch leaves the exit code and output unchanged;
  - exit 3 through the mount seam (plain dir, a dir with a space, the script run through a symlink), with no git call made;
  - the negative mount rows: a longer path, the dir itself, a trailing space, the path in field 4;
  - EBUSY on the unlink, tested in process;
  - the mount-table lookup: default path, the named file, a missing file;
  - the exact `removed:` and `cleanup:` lines;
  - a relative argument (`..`, a symlink, `PWD` through a symlink, a stale `PWD`, a relative `PWD`);
  - the code repo and a second worktree survive;
  - the init-state `worktree:` line;
  - migration 001 end to end, and its exit-3 stop;
  - the shipped file: no `.sh`, the shebang, the docstring, no exec bit.
- I also ran `test_state_clone_migration` (2 tests), `test_init_state`, `test_modelcheck` (this includes the missing-model check), `test_plugin`, and `test_plugin_callers`. The combined run was 98 tests, OK.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 163 tests, OK (66 skipped, discord.py absent, a Tooling gap).
- Acceptance spec files I added or edited, each run alone with `python3 -m unittest <module>` from `tests/acceptance` under `timeout 300` (`commands.acceptanceSetup` is empty). All passed:
  - `tests/acceptance/test_migrate_state.py`
  - `tests/acceptance/test_migrate_state_model.py`
  - `tests/acceptance/test_state_clone_migration.py`
- I did not run the whole acceptance suite; that run belongs to acceptance-test.

## Pre-existing tests edited

- `tests/acceptance/test_state_clone_migration.py:FakePlugin.run`: added the `env=None` parameter and passed it through. The ticket allows this ("in `test_state_clone_migration.py`, making `FakePlugin` reusable"). No assertion changed.

## Doc claims

- `scripts/migrate-state.py` module docstring: the old header with `migrate-state.sh` changed to `migrate-state.py`. "(older init-state.sh)" stays, because `scripts/init-state.sh` exists and ENG-295 has not landed. The one added line is "CODE_FACTORY_MOUNTINFO overrides the mount table path (/proc/self/mountinfo) for tests only." It holds because of `is_mount_point` (`open(env.get("CODE_FACTORY_MOUNTINFO") or MOUNT_TABLE)`, with `MOUNT_TABLE = "/proc/self/mountinfo"`). An empty value counts as unset, as in checkout.sh's `${CODE_FACTORY_MOUNTINFO:-...}`.
- "Exit 3, before any change", kept from the old header. Both exit-3 paths leave `<dir>` unchanged: the mount check runs before any git call (`main`), and an unlink failure returns after only the `.migrate.*` temp work, which `main`'s `finally` removes.
- `git` docstring, "Runs git with stdout and stderr passed through; raises GitFailed on a non-zero exit.": `git()` calls `subprocess.run(["git", *args])` with no capture and raises on returncode != 0.
- `is_mount_point` docstring, "Whether `path` is a mount point in the mount table: field 5 of a line, `\040` read as a space. A table that cannot be read means no mount.": the body checks `fields[4].replace("\\040", " ") == path` and returns False on `OSError`.
- `absolute` docstring, "`arg` joined to the current directory as the shell names it ($PWD when that is the same directory), with no symlink or `..` resolved.": the body returns `f"{cwd}/{arg}"`, where `cwd` is `PWD` when that is absolute and `os.path.samefile(PWD, ".")`, and `os.getcwd()` otherwise. Nothing is normalised.
- Commit message, "keeps the arguments, output lines, exit codes, and the order of destructive steps": the model's transitions pass on both impls, and `convert` keeps the `.sh` order (clone, remote and config calls, unlink, move, reset, config, fetch, status, admin removal). "CODE_FACTORY_MOUNTINFO overrides the mount table for tests" is the docstring claim above. "init-state's worktree line names migrate-state.py" is `scripts/init-state.sh:23`.

## Pinned outputs

None. The ticket asks for no engine-returned values to be pinned.

## Mutation checks

Built from:

```
at ab88ff18a50b4189e3cd14b6a846df0fdc304429 b05138651a5e4da1
```

(`mutation-items.sh` also printed `skipped tests/acceptance/models/migrate-state.json: unrecognized test file kind`.)

I ran every break in the `mutate-ENG-296` scratch, created with `checkout.sh scratch "$PROJECT_DIR" mutate-ENG-296 eng-296-port-migrate-state eng-296-port-migrate-state` at ab88ff1. The task checkout was clean, so nothing was copied in. No provisioning was needed: the tests are stdlib only, there is no codegen, and there is no lockfile. The runner `/tmp/implementer-ENG-296/mut.py` applied one break, ran the one test method with `python3 -m unittest <module.Class.test>` under `timeout 300`, parsed the FAIL blocks, then ran `git checkout -- .` and `git diff --exit-code` before the next break. It made a second pass for three breaks (262 worktree claim, 153 claim, 165) in a re-created scratch at the same tip. Each scratch was removed with `checkout.sh remove`.

`tree-record.py` on the task checkout gave `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, with no status entries, at each of these points: before the first scratch, after its removal, before the second scratch, and after its removal. All four match.

Below, T = `tests/acceptance/test_migrate_state.py`, P = `scripts/migrate-state.py`, M = `migrations/001-state-clone.sh`, I = `scripts/init-state.sh`. Each row gives the item, the break, and the assertion that failed. A failing line written `:123->:91` means the failure was raised in the helper at line 91, called from line 123.

| item | break | alternative (stated choice) | failing assertion |
|------|-------|-----------------------------|-------------------|
| tests/acceptance/test_migrate_state.py:91 | P:78 add `os.unlink(.git)` before the clone | | T:91 (via T:123, row `clone`) |
| tests/acceptance/test_migrate_state.py:93 | P:78 append `\n` to the `.git` file at the start of convert | | T:93 (via T:123) |
| tests/acceptance/test_migrate_state.py:94 | P:134 `shutil.rmtree(tmp)` -> `pass` | | T:94 (via T:123) |
| tests/acceptance/test_migrate_state.py:104 | P:31-32 `git()` never raises | | T:121 |
| claim tests/acceptance/test_migrate_state.py:104 "each pre-move git failure stops the run" | P:31-32 `git()` never raises | | T:121 |
| claim tests/acceptance/test_migrate_state.py:104 "with the old git file in place" | P:78 unlink `.git` before the clone | | T:123->T:91 |
| tests/acceptance/test_migrate_state.py:115 | row `clone`: P:79 clone via `subprocess.run` (failure ignored) | | T:121 [clone] |
| tests/acceptance/test_migrate_state.py:115 | row `remote set-url with an origin`: P:81 set-url failure ignored | | T:121 [remote set-url with an origin] |
| tests/acceptance/test_migrate_state.py:115 | row `remote remove with no origin`: P:85 remove failure ignored | | T:121 [remote remove with no origin] |
| tests/acceptance/test_migrate_state.py:115 | row `config of the branch remote`: P:82 config failure ignored | | T:121 [config of the branch remote] |
| tests/acceptance/test_migrate_state.py:115 | row `config of the branch merge`: P:83 config failure ignored | | T:121 [config of the branch merge] |
| tests/acceptance/test_migrate_state.py:121 | P:136 `return e.code` -> `return 1` | | T:121 |
| tests/acceptance/test_migrate_state.py:122 | P:78 print `migrated: early` at the start of convert | | T:122 |
| tests/acceptance/test_migrate_state.py:123 | P:78 unlink `.git` before the clone | | T:123->T:91 |
| tests/acceptance/test_migrate_state.py:124 | P:78 `rmtree(gitdir)` at the start of convert | | T:124 |
| tests/acceptance/test_migrate_state.py:126 | P:98 fetch through `git()` (a failure raises) | | T:132 |
| claim tests/acceptance/test_migrate_state.py:126 "a failing fetch after the move" | P:98 fetch dropped | | T:131 |
| claim tests/acceptance/test_migrate_state.py:126 "leaves exit unchanged" | P:98 fetch through `git()` | | T:132 |
| claim tests/acceptance/test_migrate_state.py:126 "and output unchanged" | P:98 fetch stderr not discarded | | T:132 |
| tests/acceptance/test_migrate_state.py:131 | P:98 fetch dropped | | T:131 |
| tests/acceptance/test_migrate_state.py:132 | P:98 fetch stderr not discarded | | T:132 |
| tests/acceptance/test_migrate_state.py:133 | P:81 `remote set-url` dropped (origin stays the code repo path) | | T:133 |
| tests/acceptance/test_migrate_state.py:137 | P:117-118 mount check removed | | T:148 |
| claim tests/acceptance/test_migrate_state.py:137 "a mount at the git file" | P:117-118 mount check removed | | T:148 |
| claim tests/acceptance/test_migrate_state.py:137 "exits 3" | P:74 `return 3` -> `return 0` | | T:148 |
| claim tests/acceptance/test_migrate_state.py:137 "before any git call" | P:117-118 mount check moved after P:122 (after rev-parse and symbolic-ref) | the check after git calls | T:150 |
| tests/acceptance/test_migrate_state.py:143 | row `plain dir`: P:52 match also requires `" " in path` | | T:148 [plain dir] |
| tests/acceptance/test_migrate_state.py:143 | row `dir with a space`: P:52 `\040` not decoded | | T:148 [dir with a space] |
| tests/acceptance/test_migrate_state.py:143 | row `script run through a symlink`: P:73 `realpath(__file__)` -> `abspath(__file__)` | unresolved invocation path | T:149 [script run through a symlink] |
| tests/acceptance/test_migrate_state.py:148 | P:74 `return 3` -> `return 0` | | T:148 |
| tests/acceptance/test_migrate_state.py:149 | P:73 `python3 '` -> `bash '` | rerun line naming bash | T:149 |
| tests/acceptance/test_migrate_state.py:150 | P:117-118 check moved after P:122 | | T:150 |
| tests/acceptance/test_migrate_state.py:151 | P:118 unlink `.git` before `return normal_shell` | | T:151->T:91 |
| tests/acceptance/test_migrate_state.py:153 | P:52 `== path` -> `.startswith(path)` | prefix match | T:164 [a longer path under .git] |
| claim tests/acceptance/test_migrate_state.py:153 "a mount point other than the git file" | P:52 `.startswith(path)` | prefix match | T:164 [a longer path under .git] |
| claim tests/acceptance/test_migrate_state.py:153 "converts normally" | P:99 `migrated:` print dropped | | T:165 |
| tests/acceptance/test_migrate_state.py:157 | row `a longer path under .git`: P:52 `.startswith(path)` | prefix match | T:164 [a longer path under .git] |
| tests/acceptance/test_migrate_state.py:157 | row `the state dir itself`: P:52 `in (path, dirname(path))` | | T:164 [the state dir itself] |
| tests/acceptance/test_migrate_state.py:157 | row `the path with a trailing space`: P:52 decoded field `.strip()` | | T:164 [the path with a trailing space] |
| tests/acceptance/test_migrate_state.py:157 | row `the path in field 4`: P:52 any field matches | whole-line / substring match | T:164 [the path in field 4] |
| tests/acceptance/test_migrate_state.py:164 | P:52 `.startswith(path)` | | T:164 |
| tests/acceptance/test_migrate_state.py:165 | P:99 `migrated:` print dropped | | T:165 |
| tests/acceptance/test_migrate_state.py:166 | P:101 `rmtree(<dir>/.git)` after the admin removal | | T:166 |
| tests/acceptance/test_migrate_state.py:167 | P every `["git", ` -> `["/usr/bin/git", ` (PATH bypassed) | | T:167 |
| tests/acceptance/test_migrate_state.py:171 | P:88-89 print normal-shell, `return 0` | | T:186 |
| claim tests/acceptance/test_migrate_state.py:171 "an unlink of the git file failing with ebusy exits 3" | P:88-89 print normal-shell, `return 0` | | T:186 |
| tests/acceptance/test_migrate_state.py:186 | P:88-89 print normal-shell, `return 0` | | T:186 |
| tests/acceptance/test_migrate_state.py:187 | P:89 `return 3` without printing | | T:187 |
| tests/acceptance/test_migrate_state.py:188 | P:134 tmp not removed | | T:188->T:94 |
| tests/acceptance/test_migrate_state.py:190 | P:18 `/proc/self/mountinfo` -> `/proc/mounts` | | T:207 [variable absent] |
| claim tests/acceptance/test_migrate_state.py:190 "reads the named table" | P:46 variable ignored (`MOUNT_TABLE` only) | | T:207 [variable set] |
| claim tests/acceptance/test_migrate_state.py:190 "else proc self mountinfo" | P:18 default `/proc/mounts` | | T:207 [variable absent] |
| tests/acceptance/test_migrate_state.py:198 | row `variable absent`: P:18 default `/proc/mounts` | | T:207 [variable absent] |
| tests/acceptance/test_migrate_state.py:198 | row `variable set`: P:46 variable ignored | | T:207 [variable set] |
| tests/acceptance/test_migrate_state.py:207 | P:18 default `/proc/mounts` | | T:207 |
| tests/acceptance/test_migrate_state.py:208 | P:52 `fields[4]` -> `fields[3]` | | T:208 |
| tests/acceptance/test_migrate_state.py:210 | P:49 unreadable table -> `return True` | | T:210 |
| tests/acceptance/test_migrate_state.py:214 | P:102 `if True:` (always cleanup) | | T:225 [writable .git/worktrees] |
| claim tests/acceptance/test_migrate_state.py:214 "names the admin dir removed" | P:102 `if True:` | | T:225 [writable .git/worktrees] |
| claim tests/acceptance/test_migrate_state.py:214 "or left for cleanup" | P:102 `if False:` (always removed) | | T:225 [read-only .git/worktrees] |
| tests/acceptance/test_migrate_state.py:219 | row `writable .git/worktrees`: P:102 `if True:` | | T:225 [writable .git/worktrees] |
| tests/acceptance/test_migrate_state.py:219 | row `read-only .git/worktrees`: P:102 `if False:` | | T:225 [read-only .git/worktrees] |
| tests/acceptance/test_migrate_state.py:225 | P:102 `if True:` | | T:225 |
| tests/acceptance/test_migrate_state.py:227 | P:101 `rmtree(<dir>/.git)` after the admin removal | | T:227 |
| tests/acceptance/test_migrate_state.py:228 | P:105 `os.makedirs(gitdir)` after printing `removed:` | | T:228 [writable .git/worktrees] |
| tests/acceptance/test_migrate_state.py:230 | P:68 `os.path.abspath(f"{cwd}/{arg}")` | abspath | T:245 [a .. segment] |
| claim tests/acceptance/test_migrate_state.py:230 "joined to the current directory" | P:68 `f"/{arg}"` | | T:245 |
| claim tests/acceptance/test_migrate_state.py:230 "as written" | P:68 `os.path.abspath(...)` | abspath | T:245 [a .. segment] |
| tests/acceptance/test_migrate_state.py:241 | row `a .. segment`: P:68 `os.path.abspath(...)` | abspath | T:245 [a .. segment] |
| tests/acceptance/test_migrate_state.py:241 | row `a symlink`: P:68 `os.path.realpath(...)` | realpath | T:245 [a symlink] |
| tests/acceptance/test_migrate_state.py:241 | row `PWD naming the directory through a symlink`: P:62 `PWD` ignored (always `getcwd`) | | T:245 [PWD naming the directory through a symlink] |
| tests/acceptance/test_migrate_state.py:241 | row `PWD naming another directory`: P:64 samefile check dropped | | T:245 [PWD naming another directory] |
| tests/acceptance/test_migrate_state.py:241 | row `PWD that is relative`: P:64 absolute check dropped | | T:245 [PWD that is relative] |
| tests/acceptance/test_migrate_state.py:244 | P:62 `sys.exit(1)` for a relative argument | | T:244 |
| tests/acceptance/test_migrate_state.py:245 | P:68 `os.path.abspath(...)` | | T:245 |
| tests/acceptance/test_migrate_state.py:247 | P:101 `rmtree(dirname(gitdir))` | removal of the whole `.git/worktrees` | T:253 |
| claim tests/acceptance/test_migrate_state.py:247 "the code repo ... survive" | P:101 also `rmtree(common_dir/refs/heads)` | | T:256 |
| claim tests/acceptance/test_migrate_state.py:247 "its other worktree survive" | P:101 `rmtree(dirname(gitdir))`; also P:101 `rmtree(common_dir)` | the whole `.git/worktrees`; the common dir | T:253 |
| tests/acceptance/test_migrate_state.py:252 | P:99 `migrated:` print dropped | | T:252 |
| tests/acceptance/test_migrate_state.py:253 | P:101 `rmtree(dirname(gitdir))` | | T:253 |
| tests/acceptance/test_migrate_state.py:254 | P:101 removal dropped and P:102 `if False:` (prints `removed:`) | | T:254 |
| tests/acceptance/test_migrate_state.py:256 | P:101 also `rmtree(common_dir/refs/heads)` | | T:256 |
| tests/acceptance/test_migrate_state.py:259 | row code checkout: P:101 garbage written to `common_dir/index` | | T:260 [<root>/code] |
| tests/acceptance/test_migrate_state.py:259 | row side worktree: P:101 garbage written to `common_dir/worktrees/side/index` | | T:260 [<root>/side] |
| tests/acceptance/test_migrate_state.py:260 | P:101 garbage written to `common_dir/index` | | T:260 |
| tests/acceptance/test_migrate_state.py:262 | I:23 `migrate-state.py` -> `migrate-state.sh` | the `.sh` name | T:265 |
| claim tests/acceptance/test_migrate_state.py:262 "init state names the py" | I:23 `.py` -> `.sh` | | T:265 |
| claim tests/acceptance/test_migrate_state.py:262 "for a worktree state dir" | I:22 `-f "$dir/.git"` -> `-d` | | T:265 |
| tests/acceptance/test_migrate_state.py:265 | I:23 `.py` -> `.sh` | | T:265 |
| tests/acceptance/test_migrate_state.py:278 | M:19-20 the init-state call removed | | T:282 |
| claim tests/acceptance/test_migrate_state.py:278 "converts through the py" | P:113 `return 0` right after `absolute()` | | T:281 |
| claim tests/acceptance/test_migrate_state.py:278 "runs its later calls" | M:19-20 the init-state call removed | | T:282 |
| tests/acceptance/test_migrate_state.py:280 | P:106 `return 0` -> `return 2` | | T:280 |
| tests/acceptance/test_migrate_state.py:281 | P:113 `return 0` right after `absolute()` | | T:281 |
| tests/acceptance/test_migrate_state.py:282 | M:19-20 the init-state call removed | | T:282 |
| tests/acceptance/test_migrate_state.py:285 | P:74 `return 3` -> `return 0` | | T:287 |
| claim tests/acceptance/test_migrate_state.py:285 "stops with exit 3" | P:74 `return 0` | | T:287 |
| claim tests/acceptance/test_migrate_state.py:285 "and the normal shell output" | P:73 `python3 '` -> `bash '` | | T:288 |
| tests/acceptance/test_migrate_state.py:287 | P:74 `return 0` | | T:287 |
| tests/acceptance/test_migrate_state.py:288 | P:73 `bash '` | | T:288 |
| tests/acceptance/test_migrate_state.py:289 | M:15-18 code-repo run before migrate-state | | T:289 |
| tests/acceptance/test_migrate_state.py:290 | P:118 unlink `.git` before `return normal_shell` | | T:290->T:91 |
| tests/acceptance/test_migrate_state.py:294 | `scripts/migrate-state.sh` created | | T:295 |
| claim tests/acceptance/test_migrate_state.py:294 "the py replaces the sh" | `scripts/migrate-state.sh` created | | T:295 |
| claim tests/acceptance/test_migrate_state.py:294 "has no exec bit" | `chmod 755` P | | T:302 |
| tests/acceptance/test_migrate_state.py:295 | `scripts/migrate-state.sh` created | | T:295 |
| tests/acceptance/test_migrate_state.py:299 | P:1 shebang `#!/usr/bin/python3` | | T:299 |
| tests/acceptance/test_migrate_state.py:300 | P:3 `Usage: migrate-state.py` -> `.sh` | | T:300 |
| tests/acceptance/test_migrate_state.py:301 | P:2 docstring also names `migrate-state.sh` | | T:301 |
| tests/acceptance/test_migrate_state.py:302 | `chmod 755` P | | T:302 |

`mutation-items.sh` lists no items in `test_migrate_state_model.py`: its predicates return booleans and `ModelCase` holds the assertions. The model's transitions were checked against the real `.sh`, both live and archived, and against the `.py`, all green.

## Codegen, build, lint

- codegen: not set. build: not set.
- lint (`commands.lint`, through run.sh) exits 0. It ran `bash -n`, `py_compile`, `shellcheck -S warning` (present at /usr/bin/shellcheck), `test_allow_coverage.py`, `test_load_budget.py`, and `migration-check.py`.
- No stage was skipped, and every acceptance spec I added or edited ran.

## Searches repeated

- `migrate-state.sh` across the tree: before this change it appeared in `scripts/migrate-state.sh` (deleted) and `scripts/init-state.sh:23` (changed). Now it appears nowhere outside `migrations/`.
- `migrations/001-state-clone.sh` uses the resolver and names no extension, so it was not edited.
- No file in `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, `templates/`, or the README names the script.
- Readers of the `worktree:` line: only `commands/init.md:30` ("If `init-state.sh` printed `worktree:`"). It matches the prefix, so it accepts both forms.
- `tests/acceptance/test_init_state.py:67` checks only `startswith("worktree:")`.
- Nothing in `bot/`, `hooks/`, or `scripts/` parses the line.

## Invariant check

- Rules agree across agents: no prompt changed, and no prompt names the script.
- No owner answer is lost: nothing in `bot/` changed.
- Plugin paths stay portable: no prompt call line was added.
- State upgrades are never skipped: no state format or layout changed, and the port is behavior-identical. The model passes on both impls.
- Merging stays gated: the port calls no `gh`.
- LESSONS, fail closed: every git call before the unlink and the move raises and stops the run, which the 5-row table checks. The only lenient steps are the fetch and the admin-dir removal, as in the `.sh`.
- LESSONS, git versions: the tests assert config values and our own output, not refs a fetch creates.

## Unverified assumptions added to the ticket

- I added this to the ticket: bash 5 takes an absolute `PWD` from its environment verbatim when it names the current directory, and otherwise uses the physical directory. `main` builds a relative `<state-dir>` from `PWD` under the same rule.
- In the tests, `PWD` is set by the test and only the `.py`'s rule is pinned. I checked bash 5.2 by hand: `env PWD=<symlink> bash -c 'echo $PWD'` printed the symlink path, and a `PWD` naming another directory gave the physical cwd.

## Defects fixed in code this ticket adds or changes

None found beyond the port itself.

## Out-of-scope findings

- Kept from the `.sh` on purpose, not a defect of this diff: if the move of the clone's `.git` into place fails after the old `.git` file was unlinked (`scripts/migrate-state.py` `convert`, the `shutil.move` step; the base's `mv` at `scripts/migrate-state.sh:42`), the run exits 1 and leaves `<dir>` with no `.git`.
  - The model does not reach this case: it needs a failing same-filesystem rename. So no `[follow-up ENG-296]` BACKLOG item was filed.
  - It is worth one: restore the old `.git` file from its recorded content when the move fails.
- `tests/acceptance/fixture.py` `Scratch._build` creates `<root>/state` as `XDG_STATE_HOME`. The model test also uses `<root>/state` as the state dir. This is harmless, because migrate-state and git write nothing under `XDG_STATE_HOME`. I noted it only because it cost a debug cycle.

## Verdict
verdict: needs_review
tip: ab88ff18a50b4189e3cd14b6a846df0fdc304429
