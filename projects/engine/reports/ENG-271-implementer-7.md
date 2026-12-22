# ENG-271 implementer report 7 (rework 1)

- Ticket ENG-271, branch `eng-271-port-small-three`, tip `ca6d284ce1985ae3c63510986294ee96ee3f6dfb`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-271-port-small-three`. Base `origin/main` c4a1099. One new commit, `ca6d284`, on top of `2b0aa96`.
- Own-commit check skipped: the checkout held no `origin/eng-271-port-small-three` ref before the call, and `checkout.sh task` reused it at the same tip (`2b0aa96`).
- Both Required-fixes boxes of `## Rework 1` are ticked in the ticket.

## Files touched
- `scripts/tree-record.py`: the status listing stays bytes (`.rstrip(b"\n")`, no `.decode()`). The listing and the `hash` line are written through `sys.stdout.buffer`.
- `tests/acceptance/test_tree_record.py`: `test_hash_equals_the_shell_original_for_each_kind_of_tree` gains the row `raw non-UTF-8 name under core.quotePath false`. It sets `core.quotePath false` and writes an untracked `b'\xff.txt'`. Every row now compares `(returncode, stdout bytes)` of the port against the archived `.sh`, through a local `run_bytes`, because `Scratch.run` decodes text.
- `tests/acceptance/test_drive_loop.py:2074`: the `as_form` docstring is replaced with the review's text, verbatim.

## Tests run
- `test_tree_record*.py`: 27 OK.
- Full suite `bash scripts/test-parallel.sh`: 105/105 modules passed.
- `commands.unit`: 163 OK, 66 skipped because discord.py is absent (a REPO.md Tooling gap).
- Full `commands.lint` string: rc 0. That covers bash -n, py_compile, shellcheck, `test_allow_coverage.py` (20 OK), `test_load_budget.py` (8 OK), and `migration-check.sh`.
- Invariant encoded: for every tree kind, including a raw non-UTF-8 path, the port's exit code and stdout bytes equal the archived `.sh`'s.
- No acceptance spec file outside the harness's own module tests was added.

## Pre-existing tests edited
- `tests/acceptance/test_tree_record.py:test_hash_equals_the_shell_original_for_each_kind_of_tree`: this test was added by this ticket. It gains a row, and it now compares the exit code and stdout as bytes. Allowed by Rework 1, item 1.
- `tests/acceptance/test_drive_loop.py:PluginUpdateTest.as_form`: only the docstring changed. Allowed by Rework 1, item 2.

## Doc claims
- `"""Makes the copy hold a resolved name in \`form\` (\`sh\` or \`py\`): a copy already in that form is kept, else its file is replaced by a stand-in."""`
  - `test_drive_loop.py:as_form` returns early when `self.script(name)` already ends in `.<form>`.
  - Otherwise it removes the file and writes the `py_form` or `.sh` stand-in.

## Pinned outputs
None new.

## Mutation checks
`at ca6d284ce1985ae3c63510986294ee96ee3f6dfb 3aee1d8b176abdee`

| item | break (`file:line`, change) | alternative / note | failing line |
|------|-----------------------------|--------------------|--------------|
| tests/acceptance/test_agent_foreground_guard.py:68 | scripts/agent-foreground-guard.py:21 `REASON` starts `"xA drive pass` | | tests/acceptance/test_agent_foreground_guard.py:77 |
| tests/acceptance/test_agent_foreground_guard.py:73 | scripts/agent-foreground-guard.py:31 `is False` becomes `in (False, "false", None)` | rejected alternative: a lenient flag parse. The absent, null, and `"false"` rows each fail | tests/acceptance/test_agent_foreground_guard.py:77 |
| tests/acceptance/test_agent_foreground_guard.py:77 | the two breaks above | | tests/acceptance/test_agent_foreground_guard.py:77 |
| claim tests/acceptance/test_agent_foreground_guard.py:68 deny output is byte-equal to the shell original | scripts/agent-foreground-guard.py:21 reason text altered | | tests/acceptance/test_agent_foreground_guard.py:77 |
| tests/acceptance/test_tree_record.py:61 | scripts/tree-record.py:36 `diff --binary HEAD` becomes `diff HEAD` | binary tracked edit row fails | tests/acceptance/test_tree_record.py:95 |
| tests/acceptance/test_tree_record.py:90 | scripts/tree-record.py:35 `.decode().rstrip("\n").encode()` (strict decode, as at the bounced tip) | base behavior: rc 1 and empty stdout, against `(0, b'?? \xff.txt\nhash ...')`. Only the non-UTF-8 row fails | tests/acceptance/test_tree_record.py:95 |
| tests/acceptance/test_tree_record.py:95 | each break in this table | | tests/acceptance/test_tree_record.py:95 |
| claim tests/acceptance/test_tree_record.py:61 shell original (equal output) | scripts/tree-record.py:35 `.decode("utf-8","replace").encode()` | rejected alternative: text decode with replacement prints `\xef\xbf\xbd` for `\xff` | tests/acceptance/test_tree_record.py:95 |
| claim tests/acceptance/test_tree_record.py:61 clean tree | scripts/tree-record.py:56 digest reversed when status is empty | clean row fails | tests/acceptance/test_tree_record.py:95 |
| claim tests/acceptance/test_tree_record.py:61 tracked edit | scripts/tree-record.py:54 drops status lines starting ` M` | tracked and binary rows fail | tests/acceptance/test_tree_record.py:95 |
| claim tests/acceptance/test_tree_record.py:61 binary tracked edit | scripts/tree-record.py:36 `--binary` dropped | only the binary row fails | tests/acceptance/test_tree_record.py:95 |
| claim tests/acceptance/test_tree_record.py:61 untracked file | scripts/tree-record.py:41 `lines += b""`, so untracked files are left out of the hash | untracked, space, and non-UTF-8 rows fail | tests/acceptance/test_tree_record.py:95 |
| claim tests/acceptance/test_tree_record.py:61 untracked name with a space | scripts/tree-record.py:41 `path.split()[0]` | only the space row fails | tests/acceptance/test_tree_record.py:95 |
| claim tests/acceptance/test_tree_record.py:61 raw non-UTF-8 name under core.quotePath false | scripts/tree-record.py:35 strict `.decode()` | base behavior | tests/acceptance/test_tree_record.py:95 |
| tests/acceptance/test_tree_record.py:122 | scripts/tree-record.py:48 usage says `tree-record.sh` | | tests/acceptance/test_tree_record.py:125 |
| claim tests/acceptance/test_tree_record.py:122 usage error (exit 2) | scripts/tree-record.py:49 `return 1` | | tests/acceptance/test_tree_record.py:124 |
| claim tests/acceptance/test_tree_record.py:122 names the script | scripts/tree-record.py:48 usage says `tree-record.sh` | | tests/acceptance/test_tree_record.py:125 |
| tests/acceptance/test_tree_record.py:124 | scripts/tree-record.py:49 `return 1` | | tests/acceptance/test_tree_record.py:124 |
| tests/acceptance/test_tree_record.py:125 | scripts/tree-record.py:48 usage says `.sh` | | tests/acceptance/test_tree_record.py:125 |

- Where the breaks ran: in the `mutate-271` scratch, created at `ca6d284` by `checkout.sh scratch ... mutate-271 eng-271-port-small-three eng-271-port-small-three`.
- Copy and provisioning: the task checkout was clean, so nothing was copied or committed. No provisioning was needed (stdlib only).
- Runner: `/tmp/implementer-271/mutate.py`. Each break was reset with `git checkout -- <file>` and checked with `git diff --exit-code`.
- Cleanup: the scratch was removed with `checkout.sh remove`.
- Tree record of the task checkout: the plugin's `scripts/tree-record.sh` gave an empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, both before and after. The two match.

## Codegen, build, lint
- `codegen` and `build` are not set.
- Lint: rc 0. `py_compile` passes on the three new scripts. `retro-gather.sh` is unchanged in this pass.

## Invariant check
- Rules agree across agents: unchanged. No prompt was edited.
- Plugin paths stay portable: unchanged.
- Merging stays gated: unchanged.
- The `tree-record` fail-closed behavior holds: any git failure still exits 1 with no `hash` line.

## Unverified assumptions
None added.

## Defects fixed
`scripts/tree-record.py`: a raw non-UTF-8 path under `core.quotePath=false` crashed the port. It now prints the same bytes as the `.sh`. Covered by the new row of `test_hash_equals_the_shell_original_for_each_kind_of_tree`.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: ca6d284ce1985ae3c63510986294ee96ee3f6dfb
