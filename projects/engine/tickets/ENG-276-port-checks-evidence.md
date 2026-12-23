# ENG-276: Port checks-evidence.sh to checks-evidence.py

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Merging stays gated; Rules agree across agents; State upgrades are never skipped; Plugin paths stay portable
- **Unverified assumptions**: `gh pr view --json headRefOid --jq .headRefOid` prints the head followed by one newline, which the port strips as the shell's `$(...)` does; a child killed by a signal reports a negative `returncode` in Python, where bash reports 128 plus the signal number
- **LOC estimate**: 80 (`scripts/checks-evidence.py` about 80 lines of logic; the model, its test, and caller and doc edits excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268, ENG-274, ENG-275
- **On merge**: none
- **Source**: M7.1, M7.2, M7.6; design M7 "Ported script", Behavior rules "port of `<name>`", and "Script names in other scripts' output"; plan outline M

## Context

`scripts/checks-evidence.sh` decides whether an open PR meets Auto-merge's checks condition at its current head: it reads only, calls `required-checks` and `ci-wait`, and prints one outcome line. M7 ports every script to Python behind a total model run against the old `.sh` and the new `.py`; this is the port of `checks-evidence`. It keeps every `.sh` behavior, exit code, and line form.

## Scope

Follow the design's port order in one PR: model first (passing on the live `.sh`), then the `.py`, then callers, then delete the `.sh`.

1. **Model.** New files `tests/acceptance/models/checks-evidence.json` and `tests/acceptance/test_checks_evidence_model.py` (`ModelCase`), written against the live `.sh` with `origin.commit` pinned as Scope 5 states. Kind `one-shot`. `exits` lists every code the header documents (0, 1, 2, 5, 124, and the pass-through of a ci-wait exit). The implementer chooses state and input ids. The states must separate the cases the header and the code distinguish: `requiredChecks` empty or non-empty or unreadable; `gh pr view` failing, returning a non-head, or returning a head; a logged GREEN at the current head with the recorded head equal or different; and ci-wait exiting 0, 1, 124 with absent-or-pending required names, 124 without, or another code. Inputs include each usage error. Message text that names the script is written `{script}` in the model.
2. **Port.** New file `scripts/checks-evidence.py`, stdlib only, `#!/usr/bin/env python3`, run as `python3 <path>`. The module docstring is the old header with each `<name>.sh` changed to `.py`: `checks-evidence.sh` becomes the new script's name (the header at the base already names the `required-checks` and `ci-wait` callees by their `.py` names). Behavior to keep, from the `.sh`:
   - usage: 4 or 5 arguments; `<host/owner/repo>` and `<project-dir>` non-empty; `<pr>` a positive integer in ASCII digits; `[bound-seconds]` (default 300) a positive integer in ASCII digits. Anything else prints `usage: <script> ...` on stderr, exits 2, and makes no gh call. The old-shape calls with a trailing `true`/`false` stay usage errors.
   - the factory dir is the grandparent of `<project-dir>`. `required-checks` runs first, through `plugin.script_cmd`, as a subprocess with its stderr passed through; when it exits non-zero the script prints `#<pr>: checks not judged (autoMerge.requiredChecks in <factory>/REPO.md is unreadable)` on stdout and exits 5, with no gh call.
   - `gh pr view <pr> --repo <repo> --json headRefOid --jq .headRefOid`: a failure prints `#<pr>: no current head (gh pr view failed)` and exits 1; a value that is not 7 to 40 lowercase hex characters (trailing newlines stripped first) prints `#<pr>: no current head (gh pr view returned '<value>')` and exits 1. The current head is the one from gh, never the recorded head. The text `no current head` is what `automerge.py` matches, so it does not change.
   - with `requiredChecks` empty and the current head equal to the recorded head, a line `#<pr> babysit: GREEN at <head>` in any `<project-dir>/reports/run-*.md` followed by a non-hex character or the end of the line prints `#<pr>: qualified at <head> (logged babysit GREEN)` and exits 0. The match stays unanchored at the front, as the `grep` is. With `requiredChecks` non-empty, no logged GREEN counts. An unreadable or absent log is a miss, not an error.
   - otherwise run `ci-wait` through `plugin.script_cmd` with `<repo> <pr> 30 --factory <factory> --bound <bound>`; its stdout goes to this script's stderr, and its captured stderr is then written to this script's stderr. Exit 0 prints `#<pr>: qualified at <head> (checks passed)`. Exit 124 prints `#<pr>: not qualified at <head> (required checks absent or pending after <bound>s: <names>)` when ci-wait's stderr holds its bound line naming the names, else `... (checks still pending after <bound>s)`. Any other code prints `#<pr>: not qualified at <head> (ci-wait.py exited <code>)`. In every case the script exits with ci-wait's code (a signal death maps to 128 plus the signal, as bash does).
   - Script names in messages (owner answer, design "Script names in other scripts' output"): the line naming `ci-wait` carries the `.py` name, and the parse of ci-wait's bound line accepts a `ci-wait.sh:` and a `ci-wait.py:` prefix. At this PR's base `checks-evidence.sh` already holds ci-wait's port edits (its call line and message text); the port keeps the text it finds there and adds the both-forms parse if it is not already in it.
3. **Callers.**
   - Printed command strings and calls: `scripts/babysit.py`, `scripts/gate.py`, `scripts/open-pr.py` call it through `script_cmd` since the resolver ticket, so they need no call edit; the printed command now reads `python3 <path>/checks-evidence.py ...`. Tests that assert the printed form with `bash` and `.sh` change to `python3` and `.py`, as a rule: every test whose regex or literal names `checks-evidence.sh` or `bash ... checks-evidence`. Examples: `tests/acceptance/test_babysit.py`, `test_gate.py`, `test_open_pr.py`.
   - No shell script calls it; the shell callers to edit are none.
   - `tests/acceptance/test_checks_evidence.py`: every `scripts/checks-evidence.sh` run path becomes `.py`; the header test (it splits the old file at `set -uo`) reads the module docstring instead and keeps its asserted header phrases; the allow test expects the `python3` rule form (`Bash(python3 <root>/scripts/checks-evidence.py *)`) from `allow.py`.
   - `tests/acceptance/test_plugin_callers.py` (bare name `checks-evidence`, so the name rule above misses it): `PrintedTest.ROWS` has five `checks-evidence` rows (gate, babysit x3, open-pr), and `test_a_printed_command_starts_with_the_word_for_the_file_that_exists` runs each row in a `sh` and a `py` form on a copy of the live `scripts/`, removing the callee's `.sh` for the `py` form. Rule: a form needs the file it names, so a callee whose `.sh` is gone from the copied `scripts/` runs only the `py` form (its `plugin_with` removes nothing, the `.py` being the real file or an empty stub), and a callee that still has both files keeps both forms. The test decides this from the files present, not from a list of ported names, so rows for callees ported by sibling tickets (`ci-wait`, `required-checks`) follow the same rule without a further edit.
   - `tests/acceptance/test_automerge.py` (the open-PR-pass test that runs the script and its docstring), `test_required_checks_end_to_end.py` (module docstring), and any other test or stub that names the script: updated to the `.py` name. The implementer lists each test it edits.
4. **Docs and comments made untrue.** Every other mention of `checks-evidence.sh` changes to `.py`, as a rule over `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, the README, `templates/`, and script docstrings. Sites found by search: `commands/upgrade.md` (the allow-rule check list entry and each other line of that list that names it); `references/manage/drive.md`, `references/manage/merge.md`, `references/manage/prs.md` (one or more lines each); docstrings in `scripts/babysit.py`, `scripts/gate.py`, `scripts/open-pr.py`, and `scripts/merge.py` (respec 2: `merge` is ported at the current base, so its docstring, not a shell header, names it). `migrations/*` stay frozen. The `allow` rules table is not edited (it already emits both forms).
5. **Delete** `scripts/checks-evidence.sh`, and pin `origin.commit` to a commit on `main` (design M7 Contracts, model key table: "a commit on `main` whose tree holds `origin.path`"). (respec 2) ENG-275 is merged to `main` (squash commit `f4324ca`, "Port ci-wait.sh to ci-wait.py"), so the branch is no longer stacked: it is rebased onto `origin/main`, and `origin.commit` is the full SHA of the branch's merge-base with `origin/main`. A dependency branch's tip is never pinned: the repo squash-merges with head-branch deletion, so such a tip leaves every fetched ref once the dependency merges, and `modelcheck.require_history` (`tests/acceptance/modelcheck.py`) then fails every `sh` model test under `CI=true`. At the current `origin/main`, `scripts/checks-evidence.sh` and its callees (`scripts/ci-wait.py`, `scripts/required-checks.py`, `scripts/plugin.py`) are identical to the old pin `196bb49f`, so the model's states and transitions stand unchanged; only the pin moves. Who re-pins: the implementer, in the rework that rebases this branch onto `origin/main`. A later rebase onto a newer `main` (rebase agent or tech-lead before merge) needs no re-pin: the old pin stays on `main`, and a `main` commit that edits `scripts/checks-evidence.sh` would conflict with this PR's deletion of it and stop the rebase for a new pin.

**Out of scope:** fixing any quirk the model exposes (it goes to BACKLOG.md as a `[follow-up ...]` item), `required-checks` and `ci-wait` (their own ports), the `allow` table, frozen migrations, and edits to `automerge.py`'s parse of the output lines (no line form changes).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `tests/acceptance/models/checks-evidence.json` passes the checker's totality and reachability rules, and its transitions cover each exit the header documents; the model test passes against the live `.py` and the archived `.sh` at `origin.commit`. A test fails when a transition's exit or output pattern is wrong for either.
- [ ] (respec 2) The model's `origin.commit` is a commit on `main`: `git merge-base --is-ancestor <origin.commit> origin/main` exits 0, and `git diff --quiet <origin.commit> <merge-base of the branch and origin/main> -- scripts/checks-evidence.sh` exits 0 (the pinned `.sh` is the one this PR deletes). With `CI=true` the model test's `sh` cases run rather than skip or fail on `require_history`. `checks-evidence.py` exists while `checks-evidence.sh` does not.
- [ ] Usage: each of a missing project dir, an old-shape call with a trailing `true` or `false`, a non-numeric or zero or non-ASCII-digit `<pr>`, and a zero bound exits 2 with `usage:` and the `.py` name on stderr and makes no gh call (a test fails if gh is called or the `.sh` name is printed).
- [ ] `required-checks` failing exits 5, prints the `checks not judged` line naming `autoMerge.requiredChecks`, and makes no gh call.
- [ ] A `gh pr view` failure and a non-hex or too-short head each exit 1 with a `no current head` line, and nothing else runs (no `pr checks` call).
- [ ] With `requiredChecks` empty, a logged GREEN at the current head exits 0 with `qualified at <head> (logged babysit GREEN)` only when the recorded head equals the current head; a logged GREEN at a stale head, or one followed by more hex characters, does not count (the test pairs it with failing checks so a loosened match changes the exit). With `requiredChecks` non-empty, a logged GREEN at the current head does not count and `ci-wait` runs.
- [ ] After `ci-wait`: exit 0 gives `qualified at <head> (checks passed)`; exit 124 names the absent or pending required checks when ci-wait's bound line carries them, whichever of the `ci-wait.sh:` and `ci-wait.py:` prefixes it has, and otherwise reports pending checks with the bound; any other code prints a line naming `ci-wait.py` and the code. The script's own exit equals ci-wait's in each case, and ci-wait's output appears on stderr, not stdout.
- [ ] Every ported test that asserted the printed command shape for this script (babysit, gate, open-pr) asserts the `python3 ... checks-evidence.py` form, and the allow test asserts the `python3` rule form.
- [ ] No doc under `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, or `README.md`, and no script docstring, names `checks-evidence.sh`; frozen `migrations/` files are not edited.
- [ ] (respec 1) With `checks-evidence.sh` deleted, `test_plugin_callers.py` passes: each `checks-evidence` row's printed command starts with `python3` and the path of the real `checks-evidence.py`, and a callee that still has its `.sh` is still checked in both forms (a test fails if the `py` form tries to remove a missing `.sh`, or if the `sh` form is expected for a callee with no `.sh`).
- [ ] `test_allow_coverage.py` and `test_load_budget.py` pass, and every pre-existing test not named above keeps its assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-22

- Underspecified: `test_plugin_callers.py` uses the bare name `checks-evidence` and breaks when the `.sh` is deleted; the name rule missed it.
- Changed: Scope 3 names the test and the rule (a form runs only when its file exists); a `(respec 1)` criterion added.
- No branch work exists yet.

## Re-spec 2 - 2026-12-22

- Underspecified: "this PR's base tip" let a stacked port pin `origin.commit` to a dependency branch tip (`196bb49f`), which is not on `main` and leaves every fetched ref after the squash merge, failing `require_history` under `CI=true`; the design requires a commit on `main`, and no step re-pinned it.
- Changed: Scope 1 and 5 and criterion 2 now pin `origin.commit` to the branch's merge-base with `origin/main` after rebasing onto `main` (ENG-275 is merged), and name the implementer's rework as the re-pin step; a later rebase needs no re-pin. Site lists refreshed against the new base: `scripts/merge.py` replaces the gone `merge.sh`, and the stale `ci-wait.sh` notes are dropped.
- Branch work at `5fa384c` stands: the `.py`, the model's states and transitions, and the caller, test, and doc edits are unchanged (the `.sh` and its callees match between `196bb49f` and `origin/main`); the branch needs a rebase onto `origin/main` and a new `origin.commit`.

## Rework 1 - 2026-12-22 (review)
Source: reports/ENG-276-review-10.md; passed tips: none; bounced tip: a29cebbfa0d573c88b0eab25e40f84ee0bac4e61

### Required fixes
- [x] tests/acceptance/test_checks_evidence.py:335 - In a `mutate-276` scratch, run the breaks `repo` -> `"x/y/z"`, `pr` -> `pr + "0"`, `"30"` -> `"31"`, and `factory` -> `project` in the `script_cmd("ci-wait", ...)` call at `scripts/checks-evidence.py:108`. Confirm each fails `test_checks_evidence.py:341`. Add one row per claim, `| claim tests/acceptance/test_checks_evidence.py:335 <repo|pr|interval 30|factory> | <break> | test_checks_evidence.py:341 |`, to a new implementer report's Mutation checks, with a current `at` line.
- [x] tests/acceptance/test_checks_evidence_model.py:163 - Add the claim row `| claim tests/acceptance/test_checks_evidence_model.py:163 the live checks-evidence.sh is gone | restore scripts/checks-evidence.sh | test_checks_evidence_model.py:164 |` after running that break in the mutation scratch.
- [x] scripts/checks-evidence.py:90 - (text) Replace the docstring line with exactly:
  """Whether a reports/run-*.md line holds `#<pr> babysit: GREEN at <head>` followed by a character
  other than 0-9 and a-f, or by the end of the line."""
  (indented four spaces as the current line is; keeps the run-*.md source, the GREEN text, and the limit on the follower)
