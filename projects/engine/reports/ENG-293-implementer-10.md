# ENG-293 implementer 10 (record only)

Ticket ENG-293, branch eng-293-port-discovery, tip 3ab5ce6bc8b00983c94aec114bb3b47c12fc8b52, checkout .claude/code-factory/worktrees/eng-293-port-discovery. Record fix only: no code, ticket, or branch change. The item rows and breaks below are those of ENG-293-implementer-5.md, re-quoted against the same hash (no test file changed since). `tests/acceptance/models/discovery.json` is a non-test data file that mutation-items.sh names as skipped on stderr (exit 0); it needs no row.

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

## Verdict

verdict: needs_review
tip: 3ab5ce6bc8b00983c94aec114bb3b47c12fc8b52
