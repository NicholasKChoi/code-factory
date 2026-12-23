# ENG-290 implementer report 7

- Ticket ENG-290, branch `eng-290-port-agent-phase`, tip `5461df46df2bd3bbea1967bb63555f2f79ec1617`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-290-port-agent-phase`. Base `origin/main` 979b61a172808224a5abb6b0e327ca726c43bd92. The checkout was new (no own-commit check). Six commits.

## Files touched
- `scripts/agent-phase.py` (new): the `.sh` heredoc moved into the module; the `lock phase` call goes through `plugin.script_cmd` with output discarded and status ignored; any exception ends with exit 0.
- `scripts/agent-phase.sh`: deleted.
- `scripts/drive-loop.sh`: two comments now name `agent-phase.py`.
- `tests/acceptance/models/agent-phase.json` (new): stateful model, 60 transitions, `origin.commit` 979b61a (the base tip).
- `tests/acceptance/test_agent_phase_model.py` (new): `ModelCase` subclass.
- `tests/acceptance/test_agent_phase.py`: runs the `.py` under `sys.executable`; new rows and tests.
- `tests/acceptance/test_drive_loop.py`: not edited. All 82 tests, including every `PluginUpdateTest` test and `session_hooks`, already pass with only the `.py` (`script()` prefers `.py`, `as_form` writes its own `.sh` stub, `guard_command` returns the `.py` form).

## Tests run
- The model test passed on the live `.sh` before the `.py` existed (60/60). It now passes on both impls (the `sh` impl is the archived copy at 979b61a). States: free, held-other, held-self (phase `before`), and six recorded-phase states that are targets only (their sources are `impossible` entries). In every state the hook owner also holds a lock on the code repo, so a call that read an empty project as the current directory leaves the state.
- `test_agent_phase.py`: 5 tests pass. The original rows are kept with their expected values; only the script path and interpreter changed. Added rows: no lock owner at all (lock prints to stderr, exit 2), nesting past the recursion limit, a description stdout cannot encode (`PYTHONIOENCODING=utf-8:strict` pinned). Added tests: a plugin root with no `lock.py`/`lock.sh`; a fake `lock.py` recording argv and `CODE_FACTORY_LOCK_OWNER` (both set, project of only whitespace, prefix of only whitespace, empty project, empty prefix); the owner reaches the lock.
- Full suite `python3 scripts/test-parallel.py`: 134/134 modules (run at an earlier commit of this branch; later commits only changed `test_agent_phase.py`, rerun alone and passing). `test_allow_coverage.py`, `test_load_budget.py`, `py_compile`, `bash -n`, `shellcheck -S warning`, `migration-check.py` pass.
- Pre-existing test edited: `test_agent_phase.py` `SCRIPT` and the `hook` helper (`bash` call became `sys.executable`; bytes compared), allowed by Scope item 3. No expected value changed.

## Doc claims
- `scripts/agent-phase.py` docstring: the old header with `agent-phase.sh` changed to `agent-phase.py`.
- `# Text the stdout encoding rejects (a lone surrogate) records no phase.` (`phase_text`: the `text.encode(...)` line raises, `__main__` exits 0).
- `# Any failure, a payload that is not the hook JSON included, ends the script quietly: a hook never blocks a launch.` (`__main__`: `except Exception: pass`, `sys.exit(0)`).
- `drive-loop.sh`: `agent-phase.py's phase prefix` and `agent-phase.py's prefix for the next session`.

## Pinned outputs
None beyond the phase texts the rows and model state (`<prefix>: <agent>[ - <description>]`, cut to 120 characters after the prefix).

## Mutation checks
`mutation-items.sh` line: `at 5461df46df2bd3bbea1967bb63555f2f79ec1617 1b626987283b1941`. It skips `models/agent-phase.json` ("unrecognized test file kind") and lists no model test or `test_phases`/`test_nothing_recorded` rows; I broke those too (last table).

Ran in scratch `mutate-ENG-290` (branch tip, clean tree so nothing copied in; stdlib only, no provisioning). `tree-record.py` on the task checkout before and after: empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. Each break was reset and `git diff --exit-code` was clean. Breaks are in `scripts/agent-phase.py`.

| item | break | alternative | failing line |
|------|-------|-------------|--------------|
| tests/acceptance/test_agent_phase.py:35 | `stdout=subprocess.DEVNULL` removed (lock's `NOT HELD` reaches stdout) | | tests/acceptance/test_agent_phase.py:35 |
| tests/acceptance/test_agent_phase.py:80 | `except Exception` narrowed to `(ValueError, KeyError, TypeError)` (FileNotFoundError escapes) | | tests/acceptance/test_agent_phase.py:35 |
| claim tests/acceptance/test_agent_phase.py:80 exits quietly with no lock script | same | | tests/acceptance/test_agent_phase.py:35 |
| tests/acceptance/test_agent_phase.py:87 | `"%s %s"` separator, so the recorded argv differs | | tests/acceptance/test_agent_phase.py:115 |
| claim tests/acceptance/test_agent_phase.py:87 called with project | `if not prefix` (project check removed) | | tests/acceptance/test_agent_phase.py:115 |
| claim tests/acceptance/test_agent_phase.py:87 called with prefix | `if not project` only | | tests/acceptance/test_agent_phase.py:115 |
| tests/acceptance/test_agent_phase.py:107 | env without `CODE_FACTORY_LOCK_OWNER` (row both set) | | tests/acceptance/test_agent_phase.py:115 |
| claim tests/acceptance/test_agent_phase.py:107 whitespace-only project counts as set | `if not project.strip() or not prefix` | `.strip()` the project | tests/acceptance/test_agent_phase.py:115 |
| claim tests/acceptance/test_agent_phase.py:107 whitespace-only prefix counts as set | `if not project or not prefix.strip()` | `.strip()` the prefix | tests/acceptance/test_agent_phase.py:115 |
| tests/acceptance/test_agent_phase.py:115 | as the rows above | | tests/acceptance/test_agent_phase.py:115 |
| tests/acceptance/test_agent_phase.py:117 | owner dropped from the lock call's env | | tests/acceptance/test_agent_phase.py:119 |
| claim tests/acceptance/test_agent_phase.py:117 the inherited owner reaches the lock | same | | tests/acceptance/test_agent_phase.py:119 |
| tests/acceptance/test_agent_phase.py:119 | same | | tests/acceptance/test_agent_phase.py:119 |
| test_phases rows (:59): agent and description | `removeprefix` dropped | | tests/acceptance/test_agent_phase.py:59 |
| row no description | description always appended | | tests/acceptance/test_agent_phase.py:59 |
| row blank description | `isinstance(description, str)` without `.strip()` | | tests/acceptance/test_agent_phase.py:59 |
| row no agent | `else "unknown"` | | tests/acceptance/test_agent_phase.py:59 |
| row whitespace collapsed | `" ".join(text.split())` dropped | | tests/acceptance/test_agent_phase.py:59 |
| row long text cut | `[:121]` | | tests/acceptance/test_agent_phase.py:59 |
| test_nothing_recorded rows (:78): no prefix | `if not project` only | | tests/acceptance/test_agent_phase.py:78 |
| row another owner's lock, not json, no tool_input | prefix-only check lets the calls reach the lock | | tests/acceptance/test_agent_phase.py:78 |
| row tool_input not an object, nesting past the recursion limit | narrowed except | | tests/acceptance/test_agent_phase.py:78 |
| row no lock owner at all | `stderr=subprocess.DEVNULL` removed | | tests/acceptance/test_agent_phase.py:35 |
| row a description stdout cannot print | encode check removed | | tests/acceptance/test_agent_phase.py:78 |
| model: text-cut, agent-prefixed(-description), description-blank, whitespace-collapsed, agent-word rows | the breaks above | | modelcheck.py:381 |
| model: prefix-empty | `if not project` only | | modelcheck.py:381 |
| model: project-empty | `if not prefix` only (lock call reads `""` as the code repo's lock) | | modelcheck.py:381 |
| model: agent-blank | `isinstance(name, str)` without `.strip()` | | modelcheck.py:381 |
| model: owner-empty / owner-other / stdout silence | owner dropped, `stdout=DEVNULL` removed | | modelcheck.py:381 / test_agent_phase_model stdout check |
| model: deep-nesting | narrowed except | | modelcheck.py (exit code 0 check) |

Line numbers in the `test_phases` and `test_nothing_recorded` rows are the `assertEqual(self.phase(), ...)` lines (59 and 78); a break there fails a `subTest` named for the row.

## Codegen, build, lint
No codegen or build commands set. The lint pieces above all pass.

## Invariant check
Merging stays gated: the script only records a lock phase. Plugin paths, rules across agents, state upgrades, owner answers: no prompt, template, or bot file touched. No `agent-phase.sh` remains outside the model's `origin.path` and frozen migrations.

## Unverified assumptions added
None. The ticket's two stand. The non-UTF-8 stdin case is not pinned by the model (`ModelCase` passes text stdin) and has no unit row, since no implementation could fail it separately from non-JSON.

## Defects fixed
None found in changed code. Out-of-scope findings: none.

## Verdict
verdict: needs_review
tip: 5461df46df2bd3bbea1967bb63555f2f79ec1617
