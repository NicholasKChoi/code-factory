# ENG-276 implementer report 11 (Rework 1, review 10)

- Ticket ENG-276, branch `eng-276-port-checks-evidence`, tip `8c1098d3791e3218182396842371e59089b45090`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-276-port-checks-evidence`, base `origin/main` (5351180519d178bd78d64707de780835537982d9), not stacked.
- Own-commit check: pre-call tip `a29cebbf`; the checkout holds no `origin/eng-276-port-checks-evidence` ref, so no record or check applies. `checkout.sh task` reused the checkout unchanged.

## What changed
- `scripts/checks-evidence.py` `logged_green` docstring: replaced with the review's exact text (now lines 90-91). One commit on top of `a29cebb`. No other code or test change.
- Required-fixes 1 and 2: the claim rows below, from breaks run in `mutate-276`.

## Files touched
- `scripts/checks-evidence.py` - docstring of `logged_green` only.

## Tests run
- `CI=true python3 scripts/test-parallel.py`: 128/129 modules passed. The one failure is `test_next_property` (2 failures): `hypothesis` is not installed locally, and under `CI=true` the test fails rather than skips (REPO.md `commands.acceptance` note names this gap). Without `CI=true` it passes (2 skipped). The diff does not touch it.
- `CI=true python3 -m unittest discover -s tests/acceptance -p test_checks_evidence_model.py`: OK (py and archived sh cases ran).
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): OK (66 skipped, discord.py absent locally).
- No acceptance spec files added or edited in this pass.

## Pre-existing tests edited
None in this pass (see report 5 and 9 for earlier passes).

## Doc claims
- "Whether a reports/run-*.md line holds `#<pr> babysit: GREEN at <head>` followed by a character other than 0-9 and a-f, or by the end of the line." - `scripts/checks-evidence.py:logged_green`: the glob `reports/run-*.md` (line 93) and the regex `re.escape(f"#{pr} babysit: GREEN at {head}") + r"(?:[^0-9a-f]|$)"` (line 92), searched per line split on `\n`.

## Pinned outputs
none.

## Mutation checks
`at 8c1098d3791e3218182396842371e59089b45090 fe8f2b91c9edc3c7`

Ran in scratch `mutate-276` (created from the branch at `8c1098d`; the task checkout had no uncommitted files to copy; stdlib only, so no install or codegen). `tree-record.py` on the task checkout before and after: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times; they match.

The new breaks (claim rows for `:335` and `:163`) were run in this pass. The other rows are carried from report 9: the test files are unchanged (same hash `fe8f2b91c9edc3c7`) and the production code differs only by the one-line-longer docstring, so production line numbers after line 90 shift by one and are given at the current tip.

The `factory` break is made at the call site (`checks-evidence.py:134`, `run_ci_wait(repo, pr, project, bound)`), since `project` is not in scope inside `run_ci_wait` at line 109; this passes the project dir as ci-wait's factory, a working wrong implementation.

| item | break | failing line |
|------|-------|--------------|
| tests/acceptance/test_babysit.py:106 | `scripts/plugin.py:54` prints `bash` always | test_babysit.py:106 |
| tests/acceptance/test_babysit.py:170 | same | test_babysit.py:170 |
| tests/acceptance/test_gate.py:243 | same | test_gate.py:243 |
| tests/acceptance/test_open_pr.py:75 | `scripts/open-pr.py:81` prints `bash` always | test_open_pr.py:75 |
| tests/acceptance/test_checks_evidence.py:330 | see claims | test_checks_evidence.py:332 |
| claim tests/acceptance/test_checks_evidence.py:330 exits 128 plus the signal | `return 128 - code if code < 0 else code` -> `return code` (checks-evidence.py:118) | test_checks_evidence.py:332 |
| claim tests/acceptance/test_checks_evidence.py:330 the line reports the shell-style code (143) | same break; the line prints the raw negative code | test_checks_evidence.py:333 |
| tests/acceptance/test_checks_evidence.py:332 | same as the first claim | test_checks_evidence.py:332 |
| tests/acceptance/test_checks_evidence.py:333 | same | test_checks_evidence.py:333 |
| tests/acceptance/test_checks_evidence.py:335 | see claims | test_checks_evidence.py:341 |
| claim tests/acceptance/test_checks_evidence.py:335 repo | checks-evidence.py:109 `repo` -> `"x/y/z"` | test_checks_evidence.py:341 |
| claim tests/acceptance/test_checks_evidence.py:335 pr | checks-evidence.py:109 `pr` -> `pr + "0"` | test_checks_evidence.py:341 |
| claim tests/acceptance/test_checks_evidence.py:335 interval 30 | checks-evidence.py:109 `"30"` -> `"31"` | test_checks_evidence.py:341 |
| claim tests/acceptance/test_checks_evidence.py:335 factory | checks-evidence.py:134 `factory` -> `project` (project dir passed as ci-wait's factory) | test_checks_evidence.py:341 |
| claim tests/acceptance/test_checks_evidence.py:335 bound passed as given | checks-evidence.py:109 `"--bound", bound` -> `"--bound", "300"` | test_checks_evidence.py:341 |
| claim tests/acceptance/test_checks_evidence.py:335 default bound is 300 | `else "300"` -> `else "200"` (checks-evidence.py:125) | test_checks_evidence.py:341 |
| tests/acceptance/test_checks_evidence.py:337 | `else "200"` | test_checks_evidence.py:341 |
| tests/acceptance/test_checks_evidence.py:339 | final `return code` -> `return code or 1` (checks-evidence.py:145) | test_checks_evidence.py:339 |
| tests/acceptance/test_checks_evidence.py:340 | `(checks passed)` -> `(checks ok)` (checks-evidence.py) | test_checks_evidence.py:340 |
| tests/acceptance/test_checks_evidence.py:341 | `else "200"` | test_checks_evidence.py:341 |
| claim tests/acceptance/test_checks_evidence.py:345 factory is the grandparent with a trailing slash (rejected alternative: plain dirname) | `stripped = path.rstrip("/")` -> `stripped = path` (checks-evidence.py:50) | test_checks_evidence.py:350 |
| tests/acceptance/test_checks_evidence.py:345 | same | test_checks_evidence.py:350 |
| tests/acceptance/test_checks_evidence.py:349 | same (exit 5 only when the factory path resolves) | test_checks_evidence.py:349 |
| tests/acceptance/test_checks_evidence.py:350 | same | test_checks_evidence.py:350 |
| tests/acceptance/test_checks_evidence.py:376 | `USAGE` names `checks-evidence.sh` (checks-evidence.py:40) | test_checks_evidence.py:376 |
| tests/acceptance/test_checks_evidence.py:377 | `USAGE` gains ` (.sh) ` | test_checks_evidence.py:377 |
| tests/acceptance/test_checks_evidence.py:378 | usage printed on stdout (checks-evidence.py:44) | test_checks_evidence.py:378 |
| tests/acceptance/test_checks_evidence_model.py:163 | restore `scripts/checks-evidence.sh` | test_checks_evidence_model.py:164 |
| claim tests/acceptance/test_checks_evidence_model.py:163 the live checks-evidence.sh is gone | restore scripts/checks-evidence.sh | test_checks_evidence_model.py:164 |
| tests/acceptance/test_checks_evidence_model.py:164 | same | test_checks_evidence_model.py:164 |

Usage-table rows (not itemized by the listing) and model transitions are as in report 9.

## Codegen, build, lint
- codegen, build: not set in REPO.md.
- `commands.lint` (bash -n, py_compile, shellcheck -S warning, test_allow_coverage, test_load_budget, migration-check): exit 0.

## Invariant check
Merging stays gated, Rules agree across agents, State upgrades are never skipped, Plugin paths stay portable: upheld (docstring-only change).

## Unverified assumptions
None added.

## Defects fixed
- `scripts/checks-evidence.py:logged_green` docstring overclaimed ("not followed by a hex digit" while uppercase A-F is accepted); now matches the regex. Text only; no test.

## Out-of-scope findings
none.

## Verdict
verdict: needs_review
tip: 8c1098d3791e3218182396842371e59089b45090
