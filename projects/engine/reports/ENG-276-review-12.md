# ENG-276 review 12

- Branch `eng-276-port-checks-evidence`, tip `8c1098d3791e3218182396842371e59089b45090`, not stacked. Base
  `origin/main` `5351180519d178bd78d64707de780835537982d9`, which is also the merge-base. Diff:
  `git diff origin/main...HEAD` (19 files, 5 commits).
- This is a full review of the branch, as the caller asked. On top of that, I checked each Rework 1 Required fix
  from review 10 (bounced tip `a29cebbf`).
- I worked in scratch `review-eng-276-port-checks-evidence`.
  - The diff has no UI and `commands.preview` is empty, so no UI inspection ran.
  - `REPO.md` has no `reviewBot` block, and the repo has no `REVIEW.md`.

## Rework 1 Required fixes

1. **Landed.** Claim rows for `test_checks_evidence.py:335`. Report 11 has rows for the repo, pr, interval 30,
   and factory claims, each failing at `test_checks_evidence.py:341`.
   - The factory break was made at the call site, `checks-evidence.py:134` (`factory` -> `project`), because
     `project` is not in scope at `:109`. It is still a working wrong implementation: ci-wait gets the project
     dir where the factory belongs, and the argv assertion at `:341` catches that.
   - The bound claims are carried from report 9.
2. **Landed.** Claim row `claim tests/acceptance/test_checks_evidence_model.py:163 the live checks-evidence.sh is
   gone`, with the break "restore scripts/checks-evidence.sh" failing at `:164`.
3. **Landed verbatim.** The `(text)` fix at `scripts/checks-evidence.py:90-91`.
   - `git diff a29cebbf..HEAD` changes only that docstring.
   - The new text matches the regex `(?:[^0-9a-f]|$)` at `:92`. Each searched line comes from `split("\n")`,
     so `$` is the end of the line.
   - These facts survived: the `reports/run-*.md` source, the GREEN text, and the limit on what may follow it.

## Blocking findings

None.

## Acceptance criteria

1. **pass.**
   - The model has 14 states and 14 inputs. There are 28 state-specific transitions plus 14 `*` usage
     transitions, which together cover all 196 pairs.
   - `exits` [0,1,2,5,8,124] each appear in a transition, with 8 standing for ci-wait's pass-through.
   - The run results are the implementer's: report 11 has `CI=true` model test OK with py and archived sh cases.
     I ran no acceptance tests.
2. **pass** (respec 2).
   - `origin.commit` `5351180` is the merge-base and is `origin/main` itself, so it is an ancestor, and the
     pinned `.sh` is the one this PR deletes.
   - `scripts/checks-evidence.py` exists and `scripts/checks-evidence.sh` does not.
   - The `CI=true` sh run is from report 11.
3. **pass.**
   - The usage table at `test_checks_evidence.py:357-379` has rows for: missing project, old shapes,
     non-numeric pr, zero pr, non-ASCII pr, non-ASCII bound, empty repo, empty project, and zero bound.
   - The asserts at `:376-378` check the `.py` name, that `.sh` is absent, and that stdout is empty.
     `gh_calls() == []` checks that gh is not called.
   - The model's `*` usage transitions cover the same cases.
4. **pass.** Covered by `test_exit_5_of_the_py_exits_5_before_any_gh_call`, the model's `required-unreadable-*`
   transitions, and `TrailingSlashTest`.
5. **pass.** The model's `view-fails`, `view-empty`, and `view-short` states exit 1 with `no current head`.
   Each transition's `to` is `=`, so the gh scenario predicate holds after the run.
6. **pass.**
   - `logged-green` pairs the GREEN with watch exit 1: exit 0 only under `recorded-same`.
   - `logged-green-extended` and `logged-green-other-head` exit 1.
   - `logged-green-required` reaches ci-wait and exits 124.
7. **pass.**
   - `StubbedCiWaitTest` covers both bound-line prefixes, exit 7 (named `ci-wait.py`), signal 143, and exit 0.
   - The argv test asserts that ci-wait's stdout lands on stderr and that stdout holds only the outcome line.
   - The model covers exits 0, 1, 8, and 124 (with and without names).
8. **pass.** The `python3 ... checks-evidence.py` form is asserted at `test_babysit.py:106,170`,
   `test_gate.py:243`, and `test_open_pr.py:75`. The allow test expects
   `Bash(python3 <root>/scripts/checks-evidence.py *)`.
9. **pass.** `git grep checks-evidence\.sh` hits only the model's `origin.path` and the gone-test at
   `test_checks_evidence_model.py:164`. The diff does not touch `migrations/`.
10. **pass** (respec 1).
    - `test_plugin_callers.py:311-312` skips the `sh` form when the live `scripts/<callee>.sh` is absent.
    - `plugin_with` (`:292-304`) removes a file only if it exists, so the `py` form never removes a missing `.sh`.
11. **pass.**
    - `commands.lint`, which runs `test_allow_coverage.py` and `test_load_budget.py`, exited 0 in the scratch.
    - Every edited pre-existing test is named in Scope 3. The edits are name and interpreter swaps, plus the
      criterion-3 usage asserts and rows.
12. **pass.** No INVARIANTS.md regressions (below).

## Invariants

- **Merging stays gated:** holds. The script calls only `required-checks`, `gh pr view`, and ci-wait. No
  `pr create`, `ready`, or `merge` call is added.
  - Exit 0 needs either a logged GREEN under `not required and head == recorded` (`checks-evidence.py:131`, as
    in the `.sh`) or ci-wait exit 0.
  - An OSError from the ci-wait call gives 127, which does not qualify.
- **Rules agree across agents:** holds. The prose edits in `commands/upgrade.md` and
  `references/manage/{drive,merge,prs}.md` only swap the name.
  - `allow.py:56` already emits the `python3` rule.
  - Other mentions of the bare name `checks-evidence` (`upgrade.md:40,49`) are unaffected.
- **State upgrades are never skipped:** not touched. No REPO.md field, state format, or layout changes.
- **Plugin paths stay portable:** holds. No paths are added to commands, agents, or pipelines.

## Mutation record check

- Command run: `mutation-items.sh check <task checkout> origin/main ENG-276-implementer-5.md -9.md -11.md`.
  - It printed nothing and exited 0, apart from a note that it skipped the JSON model because it does not
    recognize the file kind.
  - The listing's hash `fe8f2b91c9edc3c7` matches report 11's `at` line.
  - No acceptance-test report exists for this ticket, so I passed no `--skip-hash` and no `--skip-item`.
- Claim rows, checked by reading:
  - `:330`: 128 plus the signal, and the 143 line.
  - `:335`: repo, pr, interval, factory, bound as given, and the default 300.
  - `:345`: the trailing-slash grandparent, with plain dirname as the rejected alternative.
  - `model:163`: present.
  - Each failing line is the claim's own assertion.
- The usage rows the listing does not itemize are covered by report 5's and report 9's row-level breaks. The
  model transitions are covered by report 5's GREEN-follower, head-equality, and required breaks.

## Linter

`commands.lint` ran in the scratch through `run.sh`: bash -n, py_compile, shellcheck -S warning,
test_allow_coverage (20 OK), test_load_budget (8 OK), and migration-check. It exited 0 with no findings.

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so I skipped this step.

## Non-blocking notes

- **Port re-traced against `origin/main:scripts/checks-evidence.sh`.** These agree with the `.sh`:
  - argument count and regexes (ASCII `[0-9]`, no leading zero), with the pr/repo/project check before the
    bound check
  - coreutils `dirname` semantics
  - the `$(...)` trailing-newline strip
  - the whole-string head match
  - the `[^0-9a-f]|$` follower, checked per `\n` line
  - an unreadable log or a directory counted as a miss
  - the order: required-checks, then gh, then the log, then ci-wait
  - `128 - code` for a signal death
  - 127 when the interpreter is missing
  - the bound-line parse anchored at the start of the line

  The ticket prescribes one difference: the `.sh` redirected ci-wait's stdout and stderr together into
  `$errs`, while the `.py` parses only stderr. `ci-wait.py:100-106` prints its bound line only on stderr and
  exits right after, so no outcome changes.
- **Blank lines (carried from review 10):** `tests/acceptance/test_checks_evidence.py:328-329` has two blank
  lines between methods inside `StubbedCiWaitTest`. The rest of the class uses one.
- **Coverage of the `bash` word:** with `merge`, `ci-wait`, and now `checks-evidence` all ported,
  `PrintedTest` (`test_plugin_callers.py:309-312`) runs no row's `sh` form. The `bash` word branch of
  `plugin.printed` (`scripts/plugin.py:54`) therefore has no test through the callers. The ticket's
  file-presence rule prescribes this, and no live caller can print the `bash` form for these callees any more.
  This is for the last-port cleanup to decide.

## Coverage

- Files reviewed: every file in the diff.
  - `scripts/checks-evidence.py`, against the base `.sh`, `scripts/ci-wait.py`, and `scripts/plugin.py`
  - the model JSON and `test_checks_evidence_model.py`
  - the edited tests: `test_checks_evidence.py`, `test_plugin_callers.py`, `test_babysit.py`, `test_gate.py`,
    `test_open_pr.py`, `test_automerge.py`, `test_required_checks_end_to_end.py`
  - the docstring edits in `babysit.py`, `gate.py`, `open-pr.py`, and `merge.py`
  - the prose edits in `commands/upgrade.md` and `references/manage/*.md`
- Siblings compared: `scripts/ci-wait.py:25-50` (plugin import, constants, usage shape) and the gone-test
  pattern in `test_ci_wait_model.py` and `test_required_checks_model.py`.
- REPO.md Review checklist: I applied the Every diff, Scripts, and Engine prompts sections (the last to the
  name-swap prose).
- Not run, per my role: acceptance and model tests. Their results come from the implementer's record.

## Verdict
verdict: APPROVE
tip: 8c1098d3791e3218182396842371e59089b45090
