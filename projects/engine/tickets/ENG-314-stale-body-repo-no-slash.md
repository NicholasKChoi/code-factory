# ENG-314: stale-body.py check rejects a repo argument without a slash as a usage error

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Merging stays gated (Paths include scripts/**; `stale-body check` PATCHes a PR body through `gh api` and never readies or merges a PR, and this fix keeps that: it adds a rejection before any `gh` call)
- **Unverified assumptions**: none
- **LOC estimate**: 25 (`scripts/stale-body.py`: one argument check in the usage-validation block; `tests/acceptance/modelcheck.py`: read an optional transition key in `_transition` and filter impls per transition in `_generate`; the model JSON row and tests excluded)
- **Depends on**: ENG-278, ENG-279, ENG-307
- **On merge**: CONTEXT.md Key surfaces: add "State-machine model files `tests/acceptance/models/<name>.json`, read only by `tests/acceptance/modelcheck.py` `load_model`; optional `transitions[].impls` limits a transition's generated tests to the impls it names"
- **Source**: BACKLOG.md follow-up of ENG-278 (`stale-body` `check` crashes when its repo argument has no `/`)

## Context

`stale-body check <host/owner/repo> ...` splits its repo argument at the first `/` (`host, slug = repo.split("/", 1)` in the `check` branch of `scripts/stale-body.py`, the same line in the heredoc of the deleted `stale-body.sh`). An argument with no `/` makes the unpack raise `ValueError`, so the script dies with a traceback and exit 1, a code its header does not document (0, 2, 3); the header says a usage error exits 2 with a stderr message and no `gh` call or change. The split runs before the PR loop, so it fails even when no PR is checked. The argument-validation block checks the PR numbers, reason, exit code, project dir, and log path but never the repo, and no test passes a slash-less repo (the tests' `REPO` constant always has slashes), so nothing caught it. Callers (`scripts/automerge.py` `stale_body`, `scripts/gate.py`, `scripts/run-pass.py`) pass the configured `<host>/<owner>/<repo>`, so the crash needs a hand-run or misconfigured call.

(respec 1) The fix makes the `.py` differ from the `.sh` it was ported from, on purpose. The model test (`tests/acceptance/modelcheck.py` `ModelCase`) runs every transition on both impls, and the `sh` impl is the copy of `stale-body.sh` at the model's `origin.commit` (`ModelCase._sh_path` falls back to `Scratch.old_scripts` once the live `.sh` is gone), which still crashes with exit 1. The model format has no way to say a transition holds for the `py` impl only: `load_model` rejects any unknown transition key, and `_generate` makes a `test_sh_<id>` and a `test_py_<id>` for every transition. Design M7 Extension points names a per-model `"origin": {"retired": true}`, unbuilt; it and advancing `origin.commit` would both drop the `sh` check of all the model's other transitions, so this ticket adds a per-transition marker instead.

Docs: `references/manage/prs.md` Batch gate (Stale PR body; names the script's header as the contract)

## Scope

`scripts/stale-body.py`, `tests/acceptance/models/stale-body.json`, and `tests/acceptance/test_stale_body_model.py` are at the base (ENG-278 is integrated). `tests/acceptance/modelcheck.py` and `tests/acceptance/test_modelcheck.py` are read in their ENG-307 end state: ENG-307 adds a `ModelCase.run_path(impl, path)` hook that `_run_transition` calls per state, a sentence about it in the module docstring, and a `test_modelcheck.py` case for it. This ticket edits `_transition`, `_generate`, and the same docstring paragraph, so it waits for ENG-307.

1. `scripts/stale-body.py`: in the `check` arm of the argument-validation block (the one that already calls `usage` with exit 2), reject a repo argument that has no `/` through the existing `usage` helper: exit 2, a stderr message that names the script and the bad repo, the usage lines, no `gh` call, no file or log change, empty stdout. The check runs with the other argument checks, before any `gh` call. Leave the later `repo.split("/", 1)` as it is. Keep the rule to "no `/`"; a one-slash value is out of scope.
2. (respec 1) `tests/acceptance/modelcheck.py`, a per-transition impl marker:
   - `_transition` accepts an optional key `impls` beside the required ones: a non-empty list of distinct impl names, each `sh` or `py`. Anything else (not a list, empty, an unknown name, a repeated name) is a `ModelError` naming the file and `transitions[<n>].impls`, in the form the other key errors use. A transition without the key holds for every impl. `Transition` carries the resolved set.
   - `_generate` creates `test_<impl>_<id>` only for the impls the transition names. The existing rule that the `py` impl exists only when its `.py` file does still applies on top.
   - Totality (`_check_total`), reachability, and the `exits` checks count every transition whatever its `impls`; the marker changes which tests are generated, nothing about what the model covers.
   - The module docstring's "One test per transition and impl is generated" becomes untrue: state that a transition's `impls` limits its tests.
3. Model: `tests/acceptance/models/stale-body.json` has a usage-error input for a slash-less repo and its transition (`from: *`, exit 2, same stderr pattern shape as the other usage inputs), marked as holding for the `py` impl only through item 2's key. `tests/acceptance/test_stale_body_model.py` builds that input's argv. The model stays total; `origin.commit` is unchanged, so every other transition keeps its `sh` test.
4. `tests/acceptance/test_stale_body.py`: add the case as rows of the `UsageTest` table that already asserts exit 2, the script name in stderr, empty stdout, no `gh` call, and an unchanged reports dir. That table runs `check` with a log and project dir that exist, so the repo argument is the only thing wrong in the new rows.
5. (respec 1) `tests/acceptance/test_modelcheck.py`: add the bad `impls` forms as rows of the `BAD_MODELS` table, and a `GeneratedTestsTest` case on the toy model (`edited_models` already edits one toy transition) for the marker's effect on generated tests. Existing tests there keep their assertions: searched the file for tests that pin the transition key set or the generated test count (`test_the_toy_is_checked_on_both_impls`, `test_py_tests_exist_only_when_the_py_file_exists`, the `unknown transition key` row, for example); none changes, since `models/toy.json` is not edited and `extra` stays an unknown key.
6. Docs and comments made untrue: the `modelcheck.py` module docstring (item 2). Searched the code repo's docs directory, its README, and its agent, command, pipeline, and reference prompts for `modelcheck`, `ModelCase`, and the model format: none describes it. Searched for `stale-body` and `host/owner/repo`: the script's own usage text already states `<host/owner/repo>` and exit 2 for a usage error, and no prompt or doc states a repo-argument format; the script's docstring stays as is.

**Out of scope:** validating the repo beyond containing a `/` (one slash, empty host or slug); changing the `gh` call forms; any other crash path in the script; the per-model `retired` flag; moving `origin.commit`; marking transitions of any other model.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `stale-body.py check` with a repo argument that has no `/`, an existing project dir and log, and no PR arguments exits 2 (not 1), prints no traceback, writes a stderr message naming `stale-body.py`, prints nothing on stdout, makes no `gh` call, and changes no file in the project dir; the same with PR arguments given. A test fails at the base, where this exits 1 with a `ValueError` traceback.
- [ ] A repo argument with slashes (`host/owner/repo`) is still accepted: the existing `check` tests keep their assertions and pass.
- [ ] (respec 1) `load_model` accepts a transition with a valid `impls` list and rejects each malformed form (not a list, empty, an unknown impl name, a repeated name) with a `ModelError` naming the file and the transition's `impls` key path. A test fails at the base, where any `impls` key is rejected as unknown.
- [ ] (respec 1) A transition whose `impls` names only `py` gets a generated `py` test and no `sh` test, while every transition without the key keeps both; a model whose only cover of a pair is a `py`-only transition still loads as total. A test fails if `_generate` ignores the key, or if the key drops the `sh` test of an unmarked transition.
- [ ] (respec 1) The stale-body model has a usage-error input for the slash-less repo, is total, and `test_stale_body_model.py` passes on both impls: the new transition is checked on `py` only, and every other transition is still checked on `sh` (from `origin.commit`) and `py`.
- [ ] Existing tests keep their assertions, including every pre-existing test in `test_modelcheck.py`; the implementer lists every test edited.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-22

- Underspecified: Scope left open how the model marks a transition only the `py` impl satisfies; the model format has no such marker, so the `sh` impl from `origin.commit` failed the new transition in every state.
- Changed: Scope adds an optional per-transition `impls` key to `modelcheck.py` (`_transition`, `_generate`, docstring) with `test_modelcheck.py` cases; the stale-body transition is marked `py`-only; Depends on adds ENG-307 (same file); Risk is now standard (shared test infrastructure).
- Branch work that stands: the `stale-body.py` check, the `UsageTest` rows, and the model input and transition at tip 69dc45e; the transition only needs the marker.
