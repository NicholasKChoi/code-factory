# ENG-286 review 6

Branch `eng-286-port-locate`, tip `ecb0600954c6414b5e9dc4573e6bde67f2ad6e84`, base `origin/main` 5351180519d178bd78d64707de780835537982d9. One commit. First review, full diff.

## Blocking findings

- scripts/locate.py:16-17 - contract (text) - The comment says "reading it in-process would change both", meaning the traceback and the exit 1. Only the traceback would change. An uncaught `json.JSONDecodeError` or `AttributeError` raised in-process also exits with status 1, so running the read in-process would not change the exit code. The diff adds this sentence, and a maintainer who believes it gets the wrong reason for the subprocess. Direction: replace the two comment lines with exactly:
  `# Run as a child so a config that is not a JSON object ends the script with the interpreter's own`
  `# traceback from "<string>" and exit 1, as it always has; reading it in-process would change the traceback.`
  Facts kept: the read runs as a child; a config that is not a JSON object ends the script with the interpreter's own traceback and exit 1; it always has; reading it in-process would change the traceback (the model pins `File "<string>", line 1, in <module>`). The fact dropped is the defect: that in-process reading would change the exit code.

## Acceptance criteria

1. Model loads, is total, `sh` passes on the live `.sh` before the `.py`, and `sh` and `py` both pass after: pass by reading, plus the implementer's record. The model has 13 states x 6 inputs = 78 pairs: 13 `from-repo`, 13 `from-repo-env-empty`, 9 `from-state-dir` plus 4 impossible, and three `*` transitions covering 39 pairs. Each pair is covered once. `_sh_path` falls back to `origin.commit` once the live `.sh` is gone. The run before the `.py` existed is not visible in a single commit, so that part rests on the implementer's report (all 39 `sh` transitions passed).
2. `origin.commit` is the base tip and its tree holds `scripts/locate.sh`; each outcome has a transition; each exit is used: pass. `git cat-file -e 5351180:scripts/locate.sh` and `5351180:scripts/code-repo.py` both succeed, and 5351180 equals `origin/main`. The outcomes map to transitions as follows:
   - env wins: `env-wins`
   - empty env: `env-empty-*`
   - relative, absolute, empty, and missing `stateDir`: `repo-config-*`
   - invalid JSON: `repo-config-invalid`
   - default dir: `repo-bare`
   - legacy used only without the default `.git`: `repo-legacy-only`, `repo-legacy-and-default`, `repo-legacy-not-git`
   - inside the state dir: `inside-*`
   - outside a git repo: `outside`, `outside-env`
   - exits: 0, 1 (`config-invalid`, `config-list`), and 128 (outside) are all used.
3. Env beats config, and an empty env is ignored: pass. `test_env_var_wins_over_config_and_default` (pre-existing) and `test_empty_env_var_is_ignored` (test_locate.py:42) cover both; an empty value taken as a path fails :44.
4. Running inside the state dir prints the same path as the code repo: pass (`LocateInsideStateTest`, test_locate.py:93-97). `locate.py` gets the repo from `plugin.script_cmd("code-repo")`.
5. A lone `code-repo.py` is run, and a failing `code-repo` is not success: pass (test_locate.py:75-83). The stub prints `/stub/repo`, which only the copied sibling can produce. The failing stub runs with `CODE_FACTORY_DIR=/elsewhere` set, so a dropped returncode check would print a path. The test asserts exit 7, empty stdout, and the stub's stderr.
6. `locate.sh` gone, `script_cmd("locate")` gives `.py`, and `run.sh` still evaluates `shellSetup`: pass. The file is deleted, test_locate.py:88 checks `script_cmd`, and `run.sh:18` keeps `set -e` semantics. The `run.sh` assertions in test_checkout.py and test_fixture.py are unchanged.
7. Docstring is the old header with the name changed (the old header never named the script), and no prompt or doc names `locate.sh`: pass. I compared the docstring line by line, and `git grep locate.sh` over commands/, agents/, pipelines/, references/, docs/, and templates/ finds nothing.
8. Every prompt call is the bare `python3 ".../locate.py"` form, and `test_allow_coverage.py` and `test_load_budget.py` pass: pass. There are 5 call sites. Both tests ran OK under `commands.lint`.
9. Tests that ran `locate.sh` now run `locate.py` with assertions unchanged, and the edited test files are listed: pass. The implementer's report lists test_checkout, test_code_repo, test_fixture, test_task_clones_migration, test_python_allow_rules_migration, and test_allow_coverage. The one restructured assertion (test_allow_coverage.py:228) is allowed by the ticket's test_allow_coverage line: the `locate.sh` key no longer exists, and the `.py` expected value is unchanged.
10. No INVARIANTS.md regressions: pass (below).

## Invariants touched

- Rules agree across agents: holds. All 5 prompt call sites, the two init.md prose mentions, and the manage.md banned-form example now name `locate.py`, and no other statement names `locate.sh`.
- Plugin paths stay portable: holds. Every call uses `${CLAUDE_PLUGIN_ROOT}`.
- Merging stays gated: holds. `locate.py` only prints a path.
- State upgrades are never skipped: not touched (no REPO.md, state format, or layout change).

## Contract and correctness trace

I compared `locate.py` against `locate.sh` at the base:
- An env value counts only when non-empty (`${CODE_FACTORY_DIR:-}` / `os.environ.get(...,"")`).
- The config is read only when the env is empty and the file test passes (`-f` / `isfile`).
- The `/*` prefix test is the same.
- The default path is formed the same way.
- The legacy rule is the same: `-e` and `os.path.exists` both follow symlinks.
- The legacy path matches `$(dirname)/$(basename)-factory` for paths with a trailing slash or a relative path.
- Trailing newlines on the `code-repo` and config output are stripped as by `$(...)`.
- A failing child exit code passes through, and the child's stderr is inherited.

Out-of-scope paths are untouched: `register.ts`, the allow table, the migrations, and the `code-repo`/`run` ports. No invented constants.

Test Bar: every item `mutation-items.sh` lists has a failing break in implementer report 5 (`check` printed only the `locate.json` skip, so the hash is current). Each failing line I read is the item's own assertion. Every test name's claims are checked by an assertion. `locate.json` rows are outside the script's reach; the implementer broke them by hand and recorded the result.

## Linter

`commands.lint` passes: bash -n, py_compile, shellcheck, test_allow_coverage (20 OK), test_load_budget (8 OK), and migration-check.

## Bot reconciliation

REPO.md has no `reviewBot` block, so the bot was not run.

## Non-blocking notes

- Claim-row format: for test_locate.py:42, :75, and :80 (and the first claim of :87), the implementer put the name claim inside the item row ("claim: ...") instead of a separate `claim <file:line>` row. The item, the claim's words, and the failing line are all present, so I accepted it.
- The model pins the Python 3.12 invalid-JSON traceback, carets included. CI and the sandbox both run 3.12. A Python upgrade in CI will need these patterns loosened or re-recorded.
- If `CODE_FACTORY_DIR` or the code-repo path contains bytes that are not valid UTF-8 under a UTF-8 locale, `print` or `text=True` decoding raises, where bash passed the bytes through. I could not reach this from production; this is a note only.
- The quirks the implementer recorded (a traceback on a non-object config, non-string `stateDir` printed through `str()`, exit 128 outside a repo even with the env set) are kept per Scope and should go to BACKLOG.md through the PR report.

## Coverage

Reviewed every file in the diff:
- scripts/locate.py, scripts/locate.sh (deleted), scripts/run.sh
- commands/drive.md, file.md, init.md, manage.md, upgrade.md
- tests/acceptance/models/locate.json, test_locate_model.py, test_locate.py
- test_allow_coverage.py, test_checkout.py, test_code_repo.py, test_fixture.py, test_python_allow_rules_migration.py, test_task_clones_migration.py

Context read:
- scripts/plugin.py, scripts/code-repo.py, scripts/allow.py (locate uses)
- tests/acceptance/modelcheck.py (ModelCase), fixture.py `Scratch.run`, test_allow.py:367
- design/M7.md "Ported script"
- Sibling ports: ci-wait.py and allow.py (plugin import shape); test_code_repo_model.py and test_test_parallel_model.py (the `s.run` override has a precedent)

Review checklist: Every diff and Scripts sections applied (no git command in `locate.py` itself; no destructive step). Engine prompts: the call-line swaps add no new step. No UI, so no inspection. I ran no acceptance or model tests.

## Required fixes

- [ ] scripts/locate.py:16 - (text) Replace the two comment lines above `READ_STATE_DIR` with exactly:
  # Run as a child so a config that is not a JSON object ends the script with the interpreter's own
  # traceback from "<string>" and exit 1, as it always has; reading it in-process would change the traceback.

## Verdict
verdict: REQUEST_CHANGES
tip: ecb0600954c6414b5e9dc4573e6bde67f2ad6e84
text-only: yes
