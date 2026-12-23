# ENG-293 implementer report 5

- Ticket: ENG-293 Port discovery.sh to discovery.py
- Branch: `eng-293-port-discovery` (base `origin/main` 5351180519d178bd78d64707de780835537982d9)
- Tip: 3ab5ce6bc8b00983c94aec114bb3b47c12fc8b52 (two commits: `c15a17dc` the model passing on the live `.sh`, then `3ab5ce6b` the port, callers, and deletion)
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-293-port-discovery`
- First pass on this branch (the checkout did not exist before the call, so no own-commit check applied).

## Files touched

- `tests/acceptance/models/discovery.json` (new): total model, kind `stateful`, `origin.path` `scripts/discovery.sh`, `origin.commit` the PR base tip; 10 states (the content of `discovery.json`), 46 inputs, exits 0/1/2.
- `tests/acceptance/test_discovery_model.py` (new): `ModelCase` subclass plus `ModelOriginTest` (`discovery.sh` gone, `discovery.py` present).
- `scripts/discovery.py` (new, mode 644): the old heredoc as the module body; usage check, `baseBranch` read, `code-repo` through `plugin.script_cmd`, the due-only fetch, and the base SHA lookup as Python.
- `scripts/discovery.sh` (deleted).
- `scripts/drive-loop.sh`: `due` call is `python3 "$plugin_root/scripts/discovery.py" due "$factory"`; `plugin_files` names `discovery.py`; log line and the two header comments name `discovery.py`.
- `scripts/next.py`: module docstring names `discovery.py due` (the call already goes through `script_cmd`).
- `pipelines/discovery.md`, `agents/discovery.md`, `commands/manage.md`, `commands/upgrade.md`: call lines use `python3 .../discovery.py`, prose names the `.py`, `upgrade.md`'s denied-call list names `discovery.py`.
- `tests/acceptance/test_discovery.py`: runs switch to `.py`; 4 new tests (plugin dir holding only `discovery.py`, `plugin.py`, `code-repo.py` without the exec bit; plugin dir without `code-repo` exits 2 naming it; a failing `code-repo` exit code passes through; shebang and docstring).
- `tests/acceptance/test_drive_loop.py`: `due exited 2` expected line, `LITERAL`, and the two `remove` steps and a docstring name `discovery.py`.
- `tests/acceptance/test_allow_coverage.py`: two synthetic call lines changed (see Pre-existing tests).

## Tests

- `test_discovery` + `test_discovery_model`: 305 run, 305 pass (model: 139 transitions x impls `sh` at the archived 5351180 file and `py`). The model also passed 139/139 on the live `.sh` before the `.py` existed (first commit).
- `python3 scripts/test-parallel.py`: 129/129 modules passed (includes `test_drive_loop`, `test_next*`, `test_plugin_callers`, `test_allow_coverage`, `test_load_budget`).
- `commands.unit` (`bot/tests`): 163 run, OK (66 skipped: `discord.py` absent locally, per REPO.md Tooling gaps).
- Invariants encoded: `due` order and exit codes, the `standalone` early-due check keyed to the `issue` mark with a failing `gh` not due, `docs` gated by the stored `sha`, `record` writes nothing on any error and merges marks without touching other scanners, `base` reads local refs without fetching, `uncovered` word-boundary matching, and exit 2 for an unreadable `REPO.md`.
- Acceptance spec files: none added (the tests are plain `unittest` model/unit tests under `tests/acceptance`; no criterion names a spec). Single-file runs: `python3 -m unittest test_discovery test_discovery_model` from `tests/acceptance`, result above.
- Criterion 9 (`next.py` against a root whose `discovery` exists only as `.py`): covered by the pre-existing `test_plugin_callers.py` row `("next.py", "discovery", ...)` with `both=False`; no edit needed.
- Criterion 10: the search of `scripts/`, `bot/`, `hooks/`, `tests/` found no reader of `discovery.sh due exited` besides `test_drive_loop.py`'s expected line (changed).

## Pre-existing tests edited

- `tests/acceptance/test_drive_loop.py:test_lock_and_due_failures_skip_discovery_and_run_the_passes`: expected line `discovery.sh due exited 2` -> `discovery.py due exited 2` (ticket Scope 3, message-name change).
- `tests/acceptance/test_drive_loop.py` `LITERAL` list and `PluginUpdateTest`/`end`-related helpers (`self.script("discovery.sh")` -> `discovery.py`, two places, one docstring): file-name change (Scope 3, plugin-updated rows).
- `tests/acceptance/test_discovery.py` (every `scripts/discovery.sh` run path -> `.py`): file-name change (Scope 3).
- `tests/acceptance/test_allow_coverage.py:AllowCoverageTest.test_base_rules_cover_the_prompt_scripts_and_push_and_rebase_need_with_prs` (lines 154-155): the two synthetic lines `bash ... discovery.sh due` / `record x` became `python3 ... discovery.py ...`. DEVIATION: Scope 3 says these strings stay as they are, but the test fails with them once `discovery.sh` is gone (the `allow` table emits the `.sh` rule only while the file exists: `no allow rule matches and the script is not exempt`). The assertions are unchanged (7 calls, no problems); earlier ports (`code-repo`, `next`) made the same edit to this test. Please confirm or amend the ticket text.

## Doc claims

- `scripts/discovery.py` docstring header: the old header with `discovery.sh` -> `discovery.py`, plus "Exit 2: <state dir>/REPO.md cannot be read (its message is on stderr), or the `code-repo` script is missing. A failing `code-repo` ends the script with its own exit code." True of `base_branch` (OSError -> stderr line, `sys.exit(2)`), `code_repo` (`FileNotFoundError` -> `sys.exit(2)`; a non-zero `code-repo` -> `sys.exit(done.returncode)`), checked by `test_discovery.py` tests at lines 280 and 286 and the model's `*-no-repo-md` transitions.
- `drive-loop.sh` comments: "`discovery.py due`" and "`issue: discovery.py due exited <rc>; discovery skipped`", true of lines 63, 66, 670-674.
- `next.py` docstring: "does not run `discovery.py due`" / "A failed `discovery.py due` is not due" (the call is `plugin.script_cmd("discovery", "due", factory)` at `next.py:312`).
- Prompt call forms (`pipelines/discovery.md:20`, `agents/discovery.md:75`) use `python3 ... discovery.py`, true of `scripts/discovery.py`'s CLI.

## Pinned outputs

- Model inputs `base-*` pin two parentless commits with identity `m <m@example.invalid>`, date `2020-01-01T00:00:00+0000`, empty tree, messages `c1` and `c2`: `5d04d50feadd3dbb8f1c55444f18f599d46cac31` and `894337a99819306e0d4568340cf122f144837b1e` (`make_commit` fails if git computes another id). Pinned `base` outputs: `base-remote-ref`, `base-key-empty`, `base-key-absent`, `base-named-branch` print the first, `base-local-branch` the second.

## Mutation checks

`at 3ab5ce6bc8b00983c94aec114bb3b47c12fc8b52 e17c7d88f85e6fcc`

Checks ran in the `mutate-ENG-293` scratch (a clone of the task branch; the task checkout had no uncommitted state, and every break was reset with `git checkout -- scripts` and a clean `git status`). `tree-record.py` on the task checkout before and after: status listing empty both times, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times (match). No provisioning needed (stdlib only; no install or codegen). Model breaks fail at `modelcheck.py:371` (exit code), `:375` (stdout/stderr lines), or `:381` (state after) of the transition named; the `test_discovery_model.py` `is_*` predicates feed `:381`.

| item | break | failing line |
|------|-------|--------------|
| tests/acceptance/test_discovery.py:274 | `discovery.py` made executable (`chmod +x`) | tests/acceptance/test_discovery.py:276 |
| claim tests/acceptance/test_discovery.py:274 runs without the exec bit | `chmod +x scripts/discovery.py` | tests/acceptance/test_discovery.py:276 |
| claim tests/acceptance/test_discovery.py:274 finds code-repo through the resolver | `scripts/discovery.py` `code_repo`: `plugin.script_cmd("code-repo", d)` replaced by `["bash", <dir>/code-repo.sh, d]` (the rejected alternative: a fixed neighbor path) | tests/acceptance/test_discovery.py:278 |
| tests/acceptance/test_discovery.py:276 | `chmod +x scripts/discovery.py` | tests/acceptance/test_discovery.py:276 |
| tests/acceptance/test_discovery.py:278 | `scripts/discovery.py` `run`: `sys.exit(0 if due else 1)` -> `sys.exit(1)` | tests/acceptance/test_discovery.py:278 |
| tests/acceptance/test_discovery.py:280 | `code_repo`: missing `code-repo` `sys.exit(2)` -> `sys.exit(1)` | tests/acceptance/test_discovery.py:283 |
| claim tests/acceptance/test_discovery.py:280 exits 2 | as above | tests/acceptance/test_discovery.py:283 |
| claim tests/acceptance/test_discovery.py:280 names code-repo | message `no script named code-repo` -> `script missing` | tests/acceptance/test_discovery.py:284 |
| tests/acceptance/test_discovery.py:283 | `sys.exit(2)` -> `sys.exit(1)` | tests/acceptance/test_discovery.py:283 |
| tests/acceptance/test_discovery.py:284 | message reworded | tests/acceptance/test_discovery.py:284 |
| tests/acceptance/test_discovery.py:286 | `code_repo`: `sys.exit(done.returncode)` -> `sys.exit(1)` | tests/acceptance/test_discovery.py:290 |
| claim tests/acceptance/test_discovery.py:286 passes code-repo's own exit code | as above (a fixed code, not the callee's) | tests/acceptance/test_discovery.py:290 |
| tests/acceptance/test_discovery.py:290 | `sys.exit(done.returncode)` -> `sys.exit(1)` | tests/acceptance/test_discovery.py:290 |
| tests/acceptance/test_discovery.py:291 | `code_repo` run with `stderr=DEVNULL` | tests/acceptance/test_discovery.py:291 |
| tests/acceptance/test_discovery.py:293 | shebang `#!/usr/bin/python3` | tests/acceptance/test_discovery.py:296 |
| claim tests/acceptance/test_discovery.py:293 starts with a python shebang | as above | tests/acceptance/test_discovery.py:296 |
| claim tests/acceptance/test_discovery.py:293 docstring names the py | usage line `discovery.py due` -> `discovery due` | tests/acceptance/test_discovery.py:298 |
| claim tests/acceptance/test_discovery.py:293 only the py | docstring gains `discovery.sh` | tests/acceptance/test_discovery.py:299 |
| tests/acceptance/test_discovery.py:296 | shebang changed | tests/acceptance/test_discovery.py:296 |
| tests/acceptance/test_discovery.py:298 | usage line renamed | tests/acceptance/test_discovery.py:298 |
| tests/acceptance/test_discovery.py:299 | docstring gains `discovery.sh` | tests/acceptance/test_discovery.py:299 |
| tests/acceptance/test_discovery_model.py:292 | `scripts/discovery.sh` recreated | tests/acceptance/test_discovery_model.py:293 |
| claim tests/acceptance/test_discovery_model.py:292 the live sh is gone | `scripts/discovery.sh` recreated | tests/acceptance/test_discovery_model.py:293 |
| claim tests/acceptance/test_discovery_model.py:292 the py exists | `scripts/discovery.py` deleted | tests/acceptance/test_discovery_model.py:294 |
| tests/acceptance/test_discovery_model.py:293 | `scripts/discovery.sh` recreated | tests/acceptance/test_discovery_model.py:293 |
| tests/acceptance/test_discovery_model.py:294 | `scripts/discovery.py` deleted | tests/acceptance/test_discovery_model.py:294 |

Model breaks (one line each; each run was the named transitions of `DiscoveryModel` for the `py` impl, in `scripts/discovery.py`):

| break | transition run | failing check |
|-------|----------------|---------------|
| `new_issue`: `> mark` -> `> 0` (ignores the `issue` mark) | `due-issue-at-mark-*` | modelcheck.py:375 |
| `new_issue`: failing gh counts as due (`returncode != 0 or ...`) | `due-gh-fails-with-issue-*`, `due-defaults-*` | modelcheck.py:375 |
| docs `sha` skip removed | `due-defaults-*` | modelcheck.py:375 |
| docs skipped whenever any sha is stored (`== sha` -> `True`) | `due-base-moved-*` | modelcheck.py:375 |
| early-due applied to every scanner | `due-newer-issue-*` | modelcheck.py:375 |
| `h` x60, `m` x1, `d` x3600, `w` x86400, decimal counts rejected | `due-forms-b`, `-c`, `-c`, `-b`, `-a` | modelcheck.py:371/375 |
| unparsable interval is 0 (due) | `due-unparsable-*` | modelcheck.py:371 |
| `--sha` ignored (stamps base) | `record-milestone-abbreviated-sha-stale` | modelcheck.py:381 |
| a failed record writes `{}` first (bad rev; bad mark) | `record-sha-not-a-commit-*`, `record-mark-without-equals-*` | modelcheck.py:381 |
| tree id accepted as a commit | `record-sha-names-a-tree-*` | modelcheck.py:371 |
| marks replaced / other scanners dropped | `record-standalone-marks-stale` | modelcheck.py:381 |
| garbage `discovery.json` fatal | `due-defaults-garbage` | modelcheck.py:371 |
| `sorted` dropped / `#n` glued to a word matches / glued to digits matches / `>=` above | `uncovered-lists-*`, `uncovered-above-*` | modelcheck.py:375 |
| non-integer `<above>` accepted | `uncovered-bad-above-*` | modelcheck.py:371 |
| report files counted | `uncovered-other-files-*` | modelcheck.py:375 |
| gh failure message dropped / gh garbage message changed | `uncovered-gh-fails-*`, `uncovered-gh-garbage-*` | modelcheck.py:375 |
| missing REPO.md exits 1 | the four `*-no-repo-md` | modelcheck.py:371 |
| local branch before `origin/<base>` / fetch for every command / fetch skipped / fetch failure fatal | `base-remote-ref-*`, `base-remote-ref-*`, `due-base-moved-*`, `due-fetch-fails-*` | modelcheck.py:375/375/375/371 |
| empty or absent `baseBranch` not main; config ignored; unresolved `base` exits 0 | `base-key-empty`, `base-key-absent`, `base-named-branch`, `base-unresolved` | modelcheck.py:371/371/375/371 |
| usage exit 2 / unknown command exit 0 | `usage-no-command-*`, `unknown-command-*` | modelcheck.py:371 |

One survivor I rewrote: removing the trailing `(?!\d)` from the `#<n>` regex never fails (greedy `\d+` makes it redundant); the break that tests the claim, `(\d+)(?!\d)` -> `(\d)`, fails `uncovered-lists-*` at modelcheck.py:375.

## Build, lint, codegen

- `commands.codegen`, `build`: empty in REPO.md; not run.
- `commands.lint`: `bash -n scripts/*.sh migrations/*.sh`, `py_compile bot scripts tests`, `shellcheck -S warning` (installed), `test_allow_coverage` (20 OK), `test_load_budget` (8 OK), `scripts/migration-check.py` (exit 0): all clean.
- Every stage ran; no acceptance spec file was added.

## Invariant check

- Rules agree across agents: every `discovery.sh` mention in `commands/`, `pipelines/`, `agents/`, `references/` is `.py` now (`grep -rn discovery.sh` finds none outside the frozen model's `origin.path` and test history).
- Merging stays gated: no `gh pr` call added. Plugin paths stay portable: call lines keep `${CLAUDE_PLUGIN_ROOT}`. State upgrades: no state format or layout changed (no migration). Bot: untouched.

## Unverified assumptions added

None beyond the ticket's list.

## Defects fixed in code this ticket adds

None found in `discovery.py`; the model and tests above exposed none beyond the `.sh` behaviors below.

## Out-of-scope findings (the port keeps these; `[follow-up ENG-293]` BACKLOG items)

- `discovery.py` (as `.sh` before): a `discovery.json` that is valid JSON but not an object (for example `[]`) makes `due` crash with an `AttributeError` traceback and exit 1, which `drive-loop.sh` logs as `discovery: not due`; a directory at that path crashes the same way (only `FileNotFoundError` and `ValueError` are caught).
- `REPO.md` `exemplars` still lists `scripts/discovery.sh` ("bash wrapper with usage header ... python heredoc"): the path is gone; that file is state, not part of this branch.

## Verdict

verdict: needs_review
tip: 3ab5ce6bc8b00983c94aec114bb3b47c12fc8b52
