# ENG-276 implementer report 9 (re-spec 2 rework)

- Ticket ENG-276, branch `eng-276-port-checks-evidence`, tip `a29cebbfa0d573c88b0eab25e40f84ee0bac4e61`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-276-port-checks-evidence`, base `origin/main` 5351180519d178bd78d64707de780835537982d9.
- Own-commit check: pre-call tip `5fa384c0`; the checkout had no `origin/eng-276-port-checks-evidence` ref, so no check applies. `checkout.sh task` reused it unchanged.

## What changed
- Rebased the three branch commits onto `origin/main` (`git rebase --onto origin/main 196bb49f`), dropping the dependency's unsquashed commits. Conflicts resolved: `scripts/merge.sh` (deleted on main; its header edit is dropped), `commands/upgrade.md`, `references/manage/merge.md`, `references/manage/prs.md`, `tests/acceptance/test_automerge.py` (took main's `merge.py` wording with `checks-evidence.py`).
- `scripts/merge.py` docstring: `checks-evidence.sh call` -> `checks-evidence.py call` (Scope 4 respec 2).
- `tests/acceptance/models/checks-evidence.json`: `origin.commit` = `5351180519d178bd78d64707de780835537982d9` (merge-base with `origin/main`). `git merge-base --is-ancestor <pin> origin/main` exits 0; `git diff --quiet <pin> origin/main -- scripts/checks-evidence.sh` exits 0.
- Port, model states, callers, tests, other docs unchanged from the earlier tip (see report 5).
- Remaining `checks-evidence.sh` strings under `scripts/` and tests: only the model JSON `origin.path` and the model test's "`.sh` is gone" check.

## Tests run
- `CI=true python3 -m unittest discover -s tests/acceptance -p test_checks_evidence_model.py`: 81 tests OK (py and archived sh cases ran, none skipped).
- `python3 scripts/test-parallel.py`: 129/129 modules passed (includes `test_allow_coverage`, `test_load_budget`, all edited tests).
- `commands.lint` chain (bash -n, py_compile, shellcheck if present, migration-check; the two prompt tests are in the suite): clean. Build, codegen empty. `commands.unit` (bot tests) not run; no bot code changed.
- No acceptance spec files added beyond unit-style tests in `tests/acceptance/`.

## Pre-existing tests edited
Same as report 5; the rebase added no new assertion changes. `test_automerge.py` docstring conflict resolved to `checks-evidence.py` plus main's `merge.py`.

## Doc claims
Name swaps only, plus the `scripts/merge.py` docstring line (`checks-evidence.py call that judged the head`); the script `scripts/checks-evidence.py` exists and prints that line form.

## Pinned outputs
none.

## Mutation checks
`at a29cebbfa0d573c88b0eab25e40f84ee0bac4e61 fe8f2b91c9edc3c7`

Ran in scratch `mutate-276` (stdlib only; no install or codegen needed). `tree-record.py` on the task checkout before and after: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. Production code and the tests are byte-identical to report 5's tip apart from the rebase and pin, so the breaks were re-run against the rebased code.

| item | break | failing line |
|------|-------|--------------|
| tests/acceptance/test_babysit.py:106 | `scripts/plugin.py:54` prints `bash` always | test_babysit.py:106 (`test_foreground_checks_evidence_in_a_drive_pass`) |
| tests/acceptance/test_babysit.py:170 | same | test_babysit.py:170 (`test_background_wait_outside_a_drive_pass`) |
| tests/acceptance/test_gate.py:243 | same | test_gate.py:243 (`test_merge_queue_with_checks_waits_first`) |
| tests/acceptance/test_open_pr.py:75 | `scripts/open-pr.py:81` prints `bash` always | test_open_pr.py:75 |
| tests/acceptance/test_checks_evidence.py:330 | see claims | see claims |
| claim test_checks_evidence.py:330 exits 128 plus the signal | `return 128 - code if code < 0 else code` -> `return code` (checks-evidence.py:117) | test_checks_evidence.py:332 |
| claim test_checks_evidence.py:330 the line reports the shell-style code (143) | same break; the line then prints the raw negative code | test_checks_evidence.py:333 |
| tests/acceptance/test_checks_evidence.py:332 | same as the first claim | test_checks_evidence.py:332 |
| tests/acceptance/test_checks_evidence.py:333 | same | test_checks_evidence.py:333 |
| tests/acceptance/test_checks_evidence.py:335 | see claims | see claims |
| claim test_checks_evidence.py:335 bound passed as given | checks-evidence.py:108 `"--bound", bound` -> `"--bound", "300"` | test_checks_evidence.py:341 (row 7) |
| claim test_checks_evidence.py:335 default bound is 300 | `else "300"` -> `else "200"` (checks-evidence.py:124) | test_checks_evidence.py:341 (row None) |
| tests/acceptance/test_checks_evidence.py:337 | `else "200"` | test_checks_evidence.py:341 |
| tests/acceptance/test_checks_evidence.py:339 | final `return code` -> `return code or 1` (checks-evidence.py:146) | test_checks_evidence.py:339 (rows 7 and None) |
| tests/acceptance/test_checks_evidence.py:340 | `(checks passed)` -> `(checks ok)` (checks-evidence.py) | test_checks_evidence.py:340 |
| tests/acceptance/test_checks_evidence.py:341 | `else "200"` | test_checks_evidence.py:341 |
| claim test_checks_evidence.py:345 factory is the grandparent with a trailing slash (rejected alternative: plain dirname) | `stripped = path.rstrip("/")` -> `stripped = path` (checks-evidence.py:50) | test_checks_evidence.py:350 |
| tests/acceptance/test_checks_evidence.py:345 | same | test_checks_evidence.py:350 |
| tests/acceptance/test_checks_evidence.py:349 | same (exit code is 5 only when the factory path resolves) | test_checks_evidence.py:349 |
| tests/acceptance/test_checks_evidence.py:350 | same | test_checks_evidence.py:350 |
| tests/acceptance/test_checks_evidence.py:376 | `USAGE` names `checks-evidence.sh` (checks-evidence.py:40) | test_checks_evidence.py:376 |
| tests/acceptance/test_checks_evidence.py:377 | `USAGE` gains ` (.sh) ` | test_checks_evidence.py:377 |
| tests/acceptance/test_checks_evidence.py:378 | line 44 prints usage on stdout | test_checks_evidence.py:378 |
| usage rows (zero pr, zero bound, empty repo, empty project) | `POSITIVE` -> `[0-9]+`; `repo and` dropped; `project and` dropped | test_checks_evidence.py usage test subTests `zero pr`, `zero bound`, `empty repo`, `empty project dir` |
| tests/acceptance/test_checks_evidence_model.py:163 | restore `scripts/checks-evidence.sh` | test_checks_evidence_model.py:164 |
| tests/acceptance/test_checks_evidence_model.py:164 | same | test_checks_evidence_model.py:164 |
| model transitions (json; not listed by mutation-items) | from report 5: GREEN follower regex, recorded-head equality, non-empty required | model test transitions `logged_green_trailing_text_recorded_same`, `logged_green_recorded_other`, `logged_green_required_recorded_same` |

The `:335` and `:339` breaks were run after the first table (bound rewrite failed row 7; `return code or 1` failed rows 7 and None, exit-code assertion first).

## Invariant check
Merging stays gated, Rules agree across agents, State upgrades, Plugin paths portable: upheld (no merge or state change; name swaps; no absolute paths in prompts).

## Unverified assumptions
Both already on the ticket; fakes: the model's python `gh` stub and the ci-wait stub that kills itself with SIGTERM.

## Defects fixed / out-of-scope findings
none.

## Verdict
verdict: needs_review
tip: a29cebbfa0d573c88b0eab25e40f84ee0bac4e61
