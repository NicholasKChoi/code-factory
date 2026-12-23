# ENG-276 review 10

- Branch `eng-276-port-checks-evidence`, tip `a29cebbfa0d573c88b0eab25e40f84ee0bac4e61`, not stacked. Base
  `origin/main` `5351180519d178bd78d64707de780835537982d9`, which is also the merge-base. Diff:
  `git diff origin/main...HEAD` (19 files, 4 commits).
- Full review, not delta mode: the last review (review 6) returned NEEDS_SPEC, not APPROVE, so no approved tip
  exists.
- Scratch `review-eng-276-port-checks-evidence`. The diff has no UI and `commands.preview` is empty, so no UI
  inspection ran. `REPO.md` has no `reviewBot` block, and the repo has no `REVIEW.md`.
- Re-spec 2 resolved review 6's spec gap. Review 6's findings 2 and 3 were blocking, but a NEEDS_SPEC review
  carries no `## Required fixes`, and report 9 does not address either one. Both are still present at this tip
  and are carried forward below.

## Blocking findings

1. `tests/acceptance/test_checks_evidence.py:335`, `tests/acceptance/test_checks_evidence_model.py:163` - test -
   the mutation record is missing claim rows.
   - `test_ci_wait_gets_the_repo_pr_interval_factory_and_bound` makes five name claims: repo, pr, interval,
     factory, and bound. Reports 5 and 9 have claim rows only for the bound (passed as given, and the default
     300). The repo, pr, interval (`30`) and factory claims have none. Report 5's item row even lists them
     ("claims: repo/pr/interval/factory args, bound | below") without rows.
   - `test_the_live_checks_evidence_sh_is_gone` has an item row but no `claim test_checks_evidence_model.py:163`
     row.
   - Why it matters: a name claim with no claim row leaves that claim's failing assertion unshown.
   - Direction: in a `mutate-276` scratch, run one break per missing claim in the `script_cmd("ci-wait", ...)`
     call at `scripts/checks-evidence.py:108`:
     - `repo` -> `"x/y/z"`
     - `pr` -> `pr + "0"`
     - `"30"` -> `"31"`
     - `factory` -> `project`

     Each should fail `test_checks_evidence.py:341`. Record each as
     `| claim tests/acceptance/test_checks_evidence.py:335 <claim> | <break> | test_checks_evidence.py:341 |`.
     Add `| claim tests/acceptance/test_checks_evidence_model.py:163 the live checks-evidence.sh is gone |
     restore scripts/checks-evidence.sh | test_checks_evidence_model.py:164 |`. Then refresh the `at` line.
2. `scripts/checks-evidence.py:90` - contract (text) - the docstring says the line is "not followed by a hex
   digit". The regex on line 91, `(?:[^0-9a-f]|$)`, accepts an uppercase `A`-`F` follower, which is a hex
   digit. So the sentence claims more than the code does. Replace line 90 with:
   ```
       """Whether a reports/run-*.md line holds `#<pr> babysit: GREEN at <head>` followed by a character
       other than 0-9 and a-f, or by the end of the line."""
   ```
   Facts kept: the `reports/run-*.md` source, the `#<pr> babysit: GREEN at <head>` text, and the limit on what
   may follow it. Only the "hex digit" wording, which is the defect, changes.

## Acceptance criteria

1. **pass.** The model passes totality and reachability, its transitions cover each documented exit, and it
   passes against the live `.py` and the archived `.sh`.
   - The model has 14 states and 14 inputs. 28 state-specific transitions plus 12 `*` transitions cover each of
     the 196 pairs once.
   - Every exit in `exits` [0,1,2,5,8,124] appears in a transition. 8 stands for ci-wait's pass-through.
   - The run result is the implementer's: report 9 records 81 model tests OK under `CI=true`, sh cases included.
     I ran no acceptance tests (per role).
2. **pass** (respec 2).
   - `git merge-base --is-ancestor 5351180 origin/main` exits 0.
   - `git diff --quiet 5351180 <merge-base> -- scripts/checks-evidence.sh` exits 0, since the pin is the
     merge-base.
   - `scripts/checks-evidence.py` exists and `scripts/checks-evidence.sh` does not.
   - The `CI=true` sh-case run is from implementer report 9.
3. **pass.** Each usage error exits 2 with `usage:` and the `.py` name and makes no gh call.
   - The `test_checks_evidence.py:357-379` table has rows for: missing project, old shapes, non-numeric, zero
     and non-ASCII pr, non-ASCII and zero bound, empty repo, empty project.
   - Asserts at :376-378 cover the `.py` name, the absence of `.sh`, and empty stdout. `gh_calls() == []` covers
     the gh call.
   - The model's `*` usage transitions cover the same cases.
4. **pass.** A required-checks failure exits 5 with the `checks not judged` line and makes no gh call. Evidence:
   `test_exit_5_of_the_py_exits_5_before_any_gh_call`, the model's `required-unreadable-*` transitions, and the
   trailing-slash test.
5. **pass.** A `gh pr view` failure and a bad head each exit 1 with `no current head`, and nothing else runs.
   Evidence: the existing fail-closed tests and the model's `view-fails`, `view-empty`, and `view-short` states.
6. **pass.** Logged GREEN rules:
   - Model `logged-green` states pair the GREEN with watch exit 1, so a loosened match changes the exit.
   - `logged-green-extended` covers a GREEN followed by one more hex character, and `logged-green-other-head`
     covers a stale head.
   - `logged-green-required` covers `requiredChecks` non-empty: ci-wait runs.
7. **pass.** After ci-wait:
   - `StubbedCiWaitTest` covers both bound-line prefixes, exit 7 (named `ci-wait.py`), signal 143, and exit 0.
     The `ci-wait.py`-exited line names the code.
   - The argv test asserts that ci-wait's stdout lands on stderr and that this script's stdout is only the
     outcome line.
   - The model covers exits 0, 1, 8, and 124, the latter with and without names.
8. **pass.** The printed command shape is `python3 ... checks-evidence.py` at `test_babysit.py:106,170`,
   `test_gate.py:243`, and `test_open_pr.py:75`. The allow test expects
   `Bash(python3 <root>/scripts/checks-evidence.py *)`.
9. **pass.** Outside `migrations/`, `git grep checks-evidence\.sh` hits only the model's `origin.path` and the
   gone-test at `test_checks_evidence_model.py:164`. The diff does not touch `migrations/`.
10. **pass** (respec 1). The filter at `test_plugin_callers.py:311-312` skips the `sh` form when the live
    `scripts/<callee>.sh` is absent. Callees that still have a `.sh` keep both forms.
11. **pass.**
    - `test_allow_coverage.py` and `test_load_budget.py` ran inside `commands.lint` (exit 0).
    - Every edited pre-existing test is named in Scope 3. The edited assertions are name and interpreter swaps
      plus the criterion-3 usage assertions.
12. **pass.** No INVARIANTS.md regressions (see Invariants).

## Invariants

- **Merging stays gated** (`scripts/**`): holds. The script still calls only `required-checks`,
  `gh pr view`, and ci-wait. The diff adds no `pr create`, `ready`, or `merge` call.
  - I traced the qualify path. Exit 0 needs either `not required and head == recorded and logged_green`
    (`checks-evidence.py:130`, the same as the `.sh`) or ci-wait exit 0.
  - An OSError from the ci-wait call maps to 127, which does not qualify.
- **Rules agree across agents** (`references/**`, `commands/**`): holds. The prose edits only swap the name.
  The `allow.py` table already emits the `python3` form that `commands/upgrade.md` now names.
- **State upgrades are never skipped:** not touched. The diff changes no REPO.md field, state format, or
  layout.
- **Plugin paths stay portable:** holds. The diff adds no paths to commands, agents, or pipelines.

## Mutation record check

- `mutation-items.sh check <task checkout> origin/main ENG-276-implementer-5.md ENG-276-implementer-9.md`
  printed nothing and exited 0. It noted the JSON model as skipped (unrecognized kind). The hash
  `fe8f2b91c9edc3c7` is current.
- Read check of the item rows: each failing line is the item's own assertion. The added usage-table rows
  (which the listing does not itemize) are covered by report 5's combined row.
- Missing claim rows: finding 1.

## Linter

`commands.lint` ran in the scratch through `run.sh`: bash -n, py_compile, shellcheck -S warning,
test_allow_coverage, test_load_budget, and migration-check. Exit 0, no findings.

## Bot reconciliation

No `reviewBot` block in REPO.md, so this step was skipped.

## Non-blocking notes

- **Port correctness against the base `.sh`, re-traced:** these agree with the `.sh`:
  - usage regexes and ASCII-only `[0-9]`
  - coreutils `dirname`
  - the `$(...)` newline strip
  - the `[^0-9a-f]|$` follower
  - an unreadable or directory log counted as a miss
  - the order: required-checks, then gh, then the log, then ci-wait
  - the signal mapping (`128 - code` for negative codes)
  - the 127 return on a missing interpreter

  One difference, prescribed by the ticket: the `.sh` sent ci-wait's stdout and stderr together into `$errs`,
  while the `.py` parses only ci-wait's stderr. ci-wait prints its bound line only on stderr, so no outcome
  changes.
- **Blank lines:** `tests/acceptance/test_checks_evidence.py:328-329` has two blank lines between methods inside
  `StubbedCiWaitTest`. The rest of the class uses one (for example `:323`).
- **Model gh stub:** `test_checks_evidence_model.py` writes its own `GH_STUB`. `test_ci_wait_model.py:13`
  imports its stub from the sibling test module. Here that is fine: the model needs a file-driven scenario that
  its state predicate reads back, and `ChecksEvidenceCase.stub_gh` bakes the scenario into the script.

## Coverage

- Files reviewed: every file in the diff.
  - `scripts/checks-evidence.py`, against `origin/main:scripts/checks-evidence.sh`
  - the model JSON and `test_checks_evidence_model.py`
  - the edited tests: `test_checks_evidence.py`, `test_plugin_callers.py`, `test_babysit.py`, `test_gate.py`,
    `test_open_pr.py`, `test_automerge.py`, `test_required_checks_end_to_end.py`
  - the docstring edits in `babysit.py`, `gate.py`, `open-pr.py`, `merge.py`
  - the prose edits in `commands/upgrade.md` and `references/manage/{drive,merge,prs}.md`
- Siblings compared: `scripts/ci-wait.py:33-48` (plugin import and usage shape), `test_ci_wait_model.py:130`,
  and `test_required_checks_model.py:103` (the gone-test pattern).
- REPO.md Review checklist: Every diff and Scripts sections applied. Engine prompts applied to the
  name-swap prose.
- Not reviewed by running: acceptance and model tests (per role). Those results are the implementer's record.

## Required fixes

- [ ] tests/acceptance/test_checks_evidence.py:335 - In a `mutate-276` scratch, run the breaks `repo` -> `"x/y/z"`, `pr` -> `pr + "0"`, `"30"` -> `"31"`, and `factory` -> `project` in the `script_cmd("ci-wait", ...)` call at `scripts/checks-evidence.py:108`. Confirm each fails `test_checks_evidence.py:341`. Add one row per claim, `| claim tests/acceptance/test_checks_evidence.py:335 <repo|pr|interval 30|factory> | <break> | test_checks_evidence.py:341 |`, to a new implementer report's Mutation checks, with a current `at` line.
- [ ] tests/acceptance/test_checks_evidence_model.py:163 - Add the claim row `| claim tests/acceptance/test_checks_evidence_model.py:163 the live checks-evidence.sh is gone | restore scripts/checks-evidence.sh | test_checks_evidence_model.py:164 |` after running that break in the mutation scratch.
- [ ] scripts/checks-evidence.py:90 - (text) Replace the docstring line with exactly:
  """Whether a reports/run-*.md line holds `#<pr> babysit: GREEN at <head>` followed by a character
  other than 0-9 and a-f, or by the end of the line."""
  (indented four spaces as the current line is; keeps the run-*.md source, the GREEN text, and the limit on the follower)

## Verdict
verdict: REQUEST_CHANGES
tip: a29cebbfa0d573c88b0eab25e40f84ee0bac4e61
text-only: no
