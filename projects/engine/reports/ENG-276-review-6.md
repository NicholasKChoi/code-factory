# ENG-276 review 6

- Branch `eng-276-port-checks-evidence`, tip `5fa384c064b0d9636a1aa43ad9cba7529fa902cc`, stacked on
  `eng-275-port-ci-wait` (`196bb49fa73c1f2073d4bd3c99bacff43490a79e`). Diff: `git diff eng-275-port-ci-wait...HEAD`
  (19 files). Full review: no earlier review or acceptance-test report of this ticket, so not delta mode.
- Scratch `review-eng-276-port-checks-evidence`. No UI in the diff, and `commands.preview` is empty, so no UI
  inspection ran. `REPO.md` has no `reviewBot` block, and the repo has no `REVIEW.md`.

## Blocking findings

1. `tests/acceptance/models/checks-evidence.json:3` - contract (spec gap) - `origin.commit` is
   `196bb49f`, the tip of the dependency branch `eng-275-port-ci-wait`. That commit is on no branch of
   `main` (`git branch -r --contains 196bb49f` lists only `origin/eng-275-port-ci-wait`). The repo
   squash-merges (`autoMerge.method: squash`) and deletes head branches on merge
   (`delete_branch_on_merge: true`). So once ENG-275 merges and this branch is rebased onto `main`,
   no ref anyone fetches holds `196bb49f`. Then `modelcheck.require_history`
   (`tests/acceptance/modelcheck.py:276-285`) fails every `sh` model test under `CI=true`, on this PR
   and on `main` after it merges (CLAUDE.md: a red main turns every open PR red). The ticket asks for
   exactly this value ("`origin.commit` set to this PR's base tip", criterion 2). The M7 design
   requires "a commit on `main` whose tree holds `origin.path`" (Contracts, model key table). For a
   stacked port these two rules contradict each other, and no agent or script re-pins the value
   (`origin.commit` appears nowhere in `agents/`, `commands/`, `references/`, `scripts/`). The value
   cannot just move to the `main` base `f04bd5d`: the `.sh` there predates ci-wait's port edits that
   the model's `ci-wait.py exited` patterns expect. Direction: the spec must decide what a stacked
   port pins and who re-pins it (see Spec gaps).
2. `tests/acceptance/test_checks_evidence.py:335`, `tests/acceptance/test_checks_evidence_model.py:163` -
   test - the mutation record is missing claim rows. The name
   `test_ci_wait_gets_the_repo_pr_interval_factory_and_bound` makes five claims, but the record has
   claim rows only for the bound (as given, and the default 300). The repo, pr, interval (`30`) and
   factory claims have none. `test_the_live_checks_evidence_sh_is_gone` has an item row but no
   `claim test_checks_evidence_model.py:163` row. Direction: run one break per missing claim in a
   mutation scratch and add each as a claim row whose failing line is `test_checks_evidence.py:341`
   (for example `"30"` -> `"31"`, `factory` -> `project`, `repo` -> `"x"`, `pr` -> `pr + "0"` in the
   `script_cmd("ci-wait", ...)` call at `scripts/checks-evidence.py:108`), plus a claim row for `:163`
   (restore `scripts/checks-evidence.sh`, fails at `:164`).
3. `scripts/checks-evidence.py:90` - contract (text) - the docstring says the line is "not followed
   by a hex digit". The regex `(?:[^0-9a-f]|$)` (line 91) accepts an uppercase `A`-`F` follower,
   which is a hex digit, so the sentence claims more than the code does. Replace it with:
   `"""Whether a reports/run-*.md line holds `#<pr> babysit: GREEN at <head>` followed by a character other than 0-9 and a-f, or by the end of the line."""`
   Facts kept: the run-*.md source, the GREEN text, and the limit on what may follow.

## Acceptance criteria

1. Model passes totality and reachability, covers each documented exit, passes on `.py` and on the
   archived `.sh`: **pass now** (evidence below), but it will fail in CI once `origin.commit` leaves the
   reachable history (finding 1). Evidence: 14 states x 14 inputs = 196 pairs; 28 specific transitions
   plus 12 `*` transitions x 14 states = 196, each covered once; every state is in `initial`. `exits`
   [0,1,2,5,8,124] each appear in a transition, and 8 stands for ci-wait's pass-through. The
   implementer's run shows 81 model tests passing on both impls (I did not run acceptance tests).
2. `origin.commit` is the base tip; the `.py` exists and the `.sh` does not: **pass** as written
   (`196bb49f` = merge-base; `test_checks_evidence_model.py:163-164`). See finding 1 for the conflict
   with the design.
3. Usage errors exit 2 with the `.py` name and make no gh call: **pass**
   (`test_checks_evidence.py` usage table rows, plus asserts at 375-379; model `*` transitions).
4. A `required-checks` failure exits 5 with the `checks not judged` line and makes no gh call:
   **pass** (`test_malformed_required_checks_exit_5_before_any_gh_call`,
   `test_exit_5_of_the_py_exits_5_before_any_gh_call`, model `required-unreadable-*`).
5. A `gh pr view` failure or a bad head exits 1 with `no current head`, and nothing else runs:
   **pass** (`test_8_failed_or_empty_gh_pr_view_fails_closed` asserts calls == [`pr view`];
   `test_head_length_matches_what_merge_accepts`; model `view-*`).
6. Logged GREEN rules: **pass** (`test_decisions` rows paired with failing checks; model
   `logged-green-*` states with watch exit 1; `logged-green-required`).
7. After ci-wait: 0, 124 with and without names, both prefixes, other codes; own exit equals
   ci-wait's; ci-wait's output on stderr: **pass** (`StubbedCiWaitTest` cases, including both prefixes
   and the stderr-equality assert at 341; model `no-log-*`, `required-absent-*`).
8. Printed command shape asserts `python3 ... checks-evidence.py`, and the allow test asserts the
   `python3` rule: **pass** (`test_babysit.py:106,170`, `test_gate.py:243`, `test_open_pr.py:75`,
   `ChecksEvidenceAllowTest`).
9. No doc or script docstring names `checks-evidence.sh`, and frozen migrations are untouched:
   **pass** (`git grep checks-evidence\.sh` outside `migrations/` hits only the model's
   `origin.path` and the gone-test; no `migrations/` change).
10. (respec 1) `test_plugin_callers.py` passes with the `.sh` deleted, and callees that still have a
    `.sh` run both forms: **pass** on substance. The `merge` rows still run both forms, and the
    `checks-evidence` and `ci-wait` rows run `py` only. The parenthetical's second clause ("a test
    fails ... if the `sh` form is expected for a callee with no `.sh`") cannot be met: `plugin_with`
    stubs the form's file, so dropping the filter at `:309` still passes, as the implementer says.
    The first clause is held by the base's existence guard at `:298`. See Notes.
11. `test_allow_coverage.py` and `test_load_budget.py` pass, and unnamed tests keep their assertions:
    **pass** (both ran in `commands.lint` and are green; every edited test file is named in Scope 3).
12. No INVARIANTS.md regressions: **pass** (below).

## Invariants

- Merging stays gated: holds. The script still runs only `gh pr view` and ci-wait, and the diff adds
  no `pr create`, `ready`, or `merge` call.
- Rules agree across agents: holds. The prose edits only swap the name, and the `automerge.py` parse of
  `no current head` and `qualified at` is unchanged.
- State upgrades are never skipped: not touched (no REPO.md field, state format, or layout change).
- Plugin paths stay portable: holds (no paths added to prompts).

## Mutation record check

`mutation-items.sh check <task checkout> eng-275-port-ci-wait ENG-276-implementer-5.md` printed nothing
blocking (exit 0; it skipped the JSON model as an unrecognized test-file kind), and the hash is current.
By reading, each item row's failing line is that item's own assertion. Missing claim rows: finding 2.

## Bot reconciliation

No `reviewBot` block in REPO.md; skipped.

## Linter

`commands.lint` (bash -n, py_compile, shellcheck -S warning, test_allow_coverage, test_load_budget,
migration-check) was run in the scratch: exit 0, no findings.

## Non-blocking notes

- Correctness of the port against the `.sh`, traced line by line: the usage regexes, the coreutils
  `dirname` (trailing slashes, `a//b`, `/`), the `$(...)` newline strip, the `[^0-9a-f]|$` follower,
  an unreadable or directory log counted as a miss, the order (required-checks, then gh), and the
  signal mapping all agree. One difference, which the ticket prescribes: the `.sh`'s
  `2>"$errs" >&2` sent ci-wait's stdout and stderr both into `$errs`, then printed and parsed them
  together. The `.py` streams ci-wait's stdout live to stderr and parses only ci-wait's stderr. ci-wait
  prints its bound line only on stderr (`ci-wait.py:102-105`), so no outcome changes. Only the
  stdout/stderr interleave on this script's stderr differs.
- Ultra-edge kept-or-not quirk: with two bound lines where the last one names nothing, bash's `$(sed)`
  drops the trailing newline and Python's join keeps it. ci-wait prints at most one bound line.
- `tests/acceptance/test_checks_evidence.py:328-329`: two blank lines between methods inside
  `StubbedCiWaitTest`. The rest of the file uses one.
- Criterion 10's parenthetical: as worded, its second clause asks for a failure that the prescribed
  `plugin_with` stub design cannot produce. Future tickets should drop it.
- Out of scope, follow-up: other M7 port tickets stacked on an unmerged dependency have the same
  `origin.commit` problem as finding 1 (for example, any port whose base is another port's branch).

## Coverage

Reviewed every file in the diff: `scripts/checks-evidence.py` (against the deleted `.sh` at the base),
the model JSON and `test_checks_evidence_model.py`, every edited test (`test_checks_evidence.py`,
`test_plugin_callers.py`, `test_babysit.py`, `test_gate.py`, `test_open_pr.py`, `test_automerge.py`,
`test_required_checks_end_to_end.py`), docstring edits in `babysit.py`, `gate.py`, `open-pr.py`, and
`merge.sh`, and the prose edits in `commands/upgrade.md` and `references/manage/{drive,merge,prs}.md`.
Sibling model tests compared: `test_required_checks_model.py:103`, `test_allow_model.py:103`, and
`test_ci_wait_model.py` (the per-scenario method pattern). The REPO.md Review checklist ran: Every
diff, plus Scripts. Engine prompts applied to the reference edits, which are name swaps only. I ran no
acceptance tests (per role). The model and suite results are the implementer's record.

## Spec gaps

- M7 design Contracts (`origin.commit`: "a commit on `main`") vs ticket Scope 1/5 and criterion 2
  ("this PR's base tip"): for a port stacked on an unmerged dependency branch, the base tip
  (`196bb49f`) never reaches `main` under squash merges with head-branch deletion. Once the dependency
  merges, `require_history` fails the `sh` model tests under `CI=true`. The spec must decide what a
  stacked port pins and who re-pins it: for example, the ticket states that `origin.commit` moves to
  the `main` commit holding the dependency's squash merge once this branch is rebased onto `main`,
  with the step owned by an implementer rework or by the tech-lead gate before merge. The
  designer/ticket stage decides, and the decision applies to every stacked M7 port.

## Verdict
verdict: NEEDS_SPEC
tip: 5fa384c064b0d9636a1aa43ad9cba7529fa902cc
