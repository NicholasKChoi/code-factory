# ENG-276 implementer report 5

- Ticket ENG-276, branch `eng-276-port-checks-evidence`, tip `5fa384c064b0d9636a1aa43ad9cba7529fa902cc`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-276-port-checks-evidence`. Base `eng-275-port-ci-wait` (196bb49fa73c1f2073d4bd3c99bacff43490a79e). The checkout did not exist before, so no own-commit check applied.
- Commits: `8c775f18` model (passing on the live `.sh`), `59b536e6` port, callers, docs and `.sh` delete, `5fa384c0` test rename.

## Files touched
- `tests/acceptance/models/checks-evidence.json`: new model, kind one-shot, 14 states, 14 inputs, `origin.commit` = base tip; exits 0,1,2,5,8,124.
- `tests/acceptance/test_checks_evidence_model.py`: new `ModelCase` (fake python `gh`, REPO.md, run log as state) plus the `.sh`-is-gone origin test.
- `scripts/checks-evidence.py`: the port (docstring is the old header with `.py` names; `plugin.script_cmd` for required-checks and ci-wait; coreutils-style `dirname` so a trailing slash on `<project-dir>` behaves as in the `.sh`; ci-wait bound-line parse accepts `ci-wait.sh:` and `ci-wait.py:`; signal death maps to 128+signal).
- `scripts/checks-evidence.sh`: deleted.
- `commands/upgrade.md`, `references/manage/{drive,merge,prs}.md`, `scripts/{babysit,gate,open-pr}.py` docstrings, `scripts/merge.sh` header: `checks-evidence.sh` -> `.py`.
- `tests/acceptance/test_checks_evidence.py`, `test_babysit.py`, `test_gate.py`, `test_open_pr.py`, `test_automerge.py`, `test_required_checks_end_to_end.py`, `test_plugin_callers.py`: edited as below.
- No docs under `docs/`, `README.md`, `agents/`, `pipelines/`, `templates/` named the script. `migrations/` untouched.

## Tests run
- `python3 scripts/test-parallel.py`: 120/120 modules passed (includes `test_checks_evidence_model`: 81 tests, py and archived sh both pass; `test_allow_coverage`, `test_load_budget`).
- `commands.lint` chain (bash -n, py_compile, shellcheck, the two prompt tests, migration-check) ran clean. `commands.unit` (bot tests) not separately run; no bot code changed. Codegen and build: empty in REPO.md.
- No acceptance spec files (harness specs) added beyond unit-style acceptance tests in `tests/acceptance/`; the model test and `test_checks_evidence.py` were run as single files.
- Invariants encoded: no gh call on usage error or exit 5; head comes from gh, logged GREEN counts only for empty requiredChecks, equal recorded head, and a non-hex follower; exit equals ci-wait's; ci-wait output on stderr; one stdout line.

## Pre-existing tests edited
- `test_checks_evidence.py`: every run path `.sh`->`.py` (`evidence`, `scripts_dir`, `run_copy`, `run_with_stub`, usage test); `test_header_lists_arguments_and_exit_codes` reads the module docstring via `ast.get_docstring` with the same phrases; `ChecksEvidenceAllowTest` expects `Bash(python3 .../checks-evidence.py *)`; stub script dirs also copy `plugin.py`. Rule: Scope 3. Added: usage rows (zero pr, non-ASCII pr, non-ASCII bound, empty repo, empty project) and stdout/stderr-name assertions; signal test; ci-wait argument and default-bound test; trailing-slash test.
- `test_babysit.py:106,170`, `test_gate.py:243`, `test_open_pr.py:75`: regex `bash ...checks-evidence\.sh` -> `python3 ...checks-evidence\.py` (Scope 3).
- `test_automerge.py` (open-PR-pass test run path and docstring), `test_required_checks_end_to_end.py` (docstring): `.py` name.
- `test_plugin_callers.py:PrintedTest.test_a_printed_command_starts_with_the_word_for_the_file_that_exists`: the `sh` form is skipped for a callee whose `.sh` is not in the live `scripts/`, decided from the files present (Scope 3, respec 1). `ci-wait` rows now run `py` only, `merge` still both. Note: the `sh` form stubs its own `.sh`, so removing the filter does not fail the test; it only avoids testing a form that has no real file.

## Doc claims
- `scripts/checks-evidence.py` docstring: the old header with names changed; behavior verified by the model on both impls.
- `scripts/plugin.py`-printed command form `python3 <path>/checks-evidence.py` asserted by test_babysit/test_gate/test_open_pr.
- Doc edits are name swaps only.

## Pinned outputs
none.

## Mutation checks
`at 5fa384c064b0d9636a1aa43ad9cba7529fa902cc 177b4ca43c0f959e`

Ran in scratch `mutate-276` (stdlib only, no dependency install or codegen needed). `tree-record.py` on the task checkout before (empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`) and after (`hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`) match. Note: the task checkout record was taken at the content of `59b536e6`; the later commit only renamed one test (no assertion changed).

| item | break | failing line |
|------|-------|--------------|
| tests/acceptance/test_babysit.py:106 | `plugin.printed` returns `bash` always (scripts/plugin.py) | test_babysit.py:106 |
| tests/acceptance/test_babysit.py:170 | same | test_babysit.py:170 |
| tests/acceptance/test_gate.py:243 | same | test_gate.py:243 |
| tests/acceptance/test_open_pr.py:75 | `open-pr.py:81` prints `bash` always | test_open_pr.py:75 |
| tests/acceptance/test_checks_evidence.py:330 | (name claims two things, below) | see claims |
| claim test_checks_evidence.py:330 exits 128 plus the signal | checks-evidence.py `return 128 - code if code < 0 else code` -> `return code` | test_checks_evidence.py:332 |
| claim test_checks_evidence.py:330 names the code the line reports | line prints `{code & 127}` | test_checks_evidence.py:333 |
| tests/acceptance/test_checks_evidence.py:332 | return raw negative code | test_checks_evidence.py:332 |
| tests/acceptance/test_checks_evidence.py:333 | `{code & 127}` in message | test_checks_evidence.py:333 |
| tests/acceptance/test_checks_evidence.py:335 | claims: repo/pr/interval/factory args, bound | below |
| claim test_checks_evidence.py:335 bound passed as given | `"--bound", "9"` | test_checks_evidence.py:341 (row 7) |
| claim test_checks_evidence.py:335 default bound 300 | default `"300"` -> `"200"` | test_checks_evidence.py:341 (row None) |
| tests/acceptance/test_checks_evidence.py:337 | `return code or 1` fails both rows; default `200` fails None only; bound `9` fails both | test_checks_evidence.py:339 / 341 |
| tests/acceptance/test_checks_evidence.py:339 | `return code or 1` | test_checks_evidence.py:339 |
| tests/acceptance/test_checks_evidence.py:340 | `(checks passed)` -> `(checks ok)` | test_checks_evidence.py:340 |
| tests/acceptance/test_checks_evidence.py:341 | bound `9` / default `200` | test_checks_evidence.py:341 |
| claim test_checks_evidence.py:345 factory is grandparent with trailing slash (rejected alternative: plain `os.path.dirname`) | `stripped = path` in `dirname` | test_checks_evidence.py:350 |
| tests/acceptance/test_checks_evidence.py:345 | same | test_checks_evidence.py:350 |
| tests/acceptance/test_checks_evidence.py:349 | exit 5 -> `sys.exit(6)` in `required_names` | test_checks_evidence.py:349 |
| tests/acceptance/test_checks_evidence.py:350 | plain dirname | test_checks_evidence.py:350 |
| tests/acceptance/test_checks_evidence.py:376 | `USAGE` names `checks-evidence.sh` | test_checks_evidence.py:376 |
| tests/acceptance/test_checks_evidence.py:377 | `USAGE` gains ` (.sh)` | test_checks_evidence.py:377 |
| tests/acceptance/test_checks_evidence.py:378 | usage also printed on stdout | test_checks_evidence.py:378 |
| usage rows added (zero pr, non-ASCII pr, non-ASCII bound, empty repo, empty project) | pr regex `[0-9]+`; pr regex accepting Arabic digits; bound regex accepting `\d`; dropping `repo and`; dropping `project and` | test_checks_evidence.py:375 (zero pr, non-ASCII pr, empty project exit), 376 (non-ASCII bound, empty repo), each in its own subTest |
| tests/acceptance/test_checks_evidence_model.py:163 | restore `scripts/checks-evidence.sh` | test_checks_evidence_model.py:164 |
| tests/acceptance/test_checks_evidence_model.py:164 | same | test_checks_evidence_model.py:164 |
| model transitions (json, not listed by mutation-items) | GREEN regex follower `(?:[^0-9a-f]|$)` -> `$`; drop `head == recorded`; drop `not required` | model test `logged_green_trailing_text_recorded_same`, `logged_green_recorded_other`, `logged_green_required_recorded_same` |

The model test also fails on the old `.sh`-name usage and every exit/pattern per transition for both impls (it passed on the live `.sh`, then on archived `.sh` and the `.py`).

## Invariant check
Merging stays gated (no merge/ready calls added), Rules agree across agents (doc names updated, no line form changed), State upgrades (no REPO.md/state change), Plugin paths portable (no absolute path in prompts): upheld.

## Unverified assumptions
Both ticket-listed (gh head newline stripped; signal death -> 128+N). Fakes: the model's python `gh` stub and the ci-wait stub that kills itself with SIGTERM (`test_a_signal_death...`).

## Defects fixed / out-of-scope findings
none. Quirks kept from the `.sh`: a log whose `run-*.md` is a directory is a miss; multiple matching bound lines are joined with newlines; `bash` passes any single-byte non-hex follower. None needs a backlog item.

## Verdict
verdict: needs_review
tip: 5fa384c064b0d9636a1aa43ad9cba7529fa902cc
