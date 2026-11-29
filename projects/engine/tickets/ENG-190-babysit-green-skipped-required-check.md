# ENG-190: A babysitter GREEN must not meet the checks condition for a skipped required check

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: medium
- **Risk**: high
- **Invariants**: Merging stays gated; Rules agree across agents; Plugin paths stay portable
- **Unverified assumptions**: `gh pr checks --json name,workflow,bucket` reports a workflow file with no `name:` under its repo-relative path (`.github/workflows/<file>`) in the `workflow` field, never the bare file name; the ticket's init offer rests on it, and the acceptance tests stub `gh`
- **LOC estimate**: 35 (prose: `commands/manage.md` Mode `babysit` GREEN handling and the Auto-merge intro, checks condition, Head pin, Stale PR body, Rebases `--in-flight`, and open-PR pass step 2 statements ~25; `commands/init.md` workflow-name offer ~3; `docs/guide.md` babysitter row ~2; one test row ~5, not counted)
- **Depends on**: ENG-181
- **On merge**: none
- **Source**: BACKLOG.md item "a babysitter GREEN after `ci-wait.sh` exits 1 for a skipped required check is still recorded as GREEN" (review ENG-181-review-6, non-blocking notes)

## Context

The prose fix is in `commands/manage.md` and `commands/init.md`; the decision it relies on is in scripts with tests. With `autoMerge.requiredChecks` set, `scripts/ci-wait.sh` exits 1 for a required check that is `skipping`, `fail`, or `cancel`; Mode `babysit` in `commands/manage.md` then launches `code-factory:babysitter`, whose tick (`agents/babysitter.md` step 2) reads `gh pr checks` without the required names, sees no failed check, and returns GREEN, and Mode `babysit` records `#<PR> babysit: GREEN at <SHA>` and says "On GREEN ... merge the PR ... if it qualifies under Auto-merge". Auto-merge's checks condition (with `requireChecks` true) lists only three sources (a `ci-wait.sh` exit 0, a drive pass's foreground `checks-evidence.sh` exit 0, the open-PR pass's own call) and none of them is a babysitter GREEN, while Head pin and Rebases `--in-flight` name "babysit GREEN" as a caller that merges, so the in-session walk's reading of a GREEN that followed a non-zero wait is undefined and can feed a PR whose required check never passed to `merge.sh`. The open-PR pass is not affected: `scripts/checks-evidence.sh` ignores a logged GREEN when `requiredChecks` is non-empty.

The second defect is in `commands/init.md` (autoMerge step, `requiredChecks` offer): it offers each workflow's `name:`, "else its file name", but GitHub names a workflow with no `name:` by its path, so a bare file name never matches the `name` or `workflow` field and the wait polls to its bound.

Docs: `commands/manage.md` Mode `babysit`, Auto-merge (conditions, Head pin), `commands/init.md` autoMerge step, `docs/guide.md` babysitter row

## Scope

The manager prose cannot read `autoMerge.requiredChecks` (`scripts/required-checks.sh`, new in ENG-181, is called only by scripts and has no allow rule), so the prose makes no conditional on the list. Instead the call is unconditional with `requireChecks` true, and the decision stays in `scripts/checks-evidence.sh`, which already counts a logged GREEN only with an empty list at an unmoved head and otherwise runs `ci-wait.sh`. No script changes.

- `commands/manage.md`, Mode `babysit` and Auto-merge, written against the end state ENG-181 leaves (the `--factory`/`--bound` call, exit 5 and 124 handling, the four-source checks condition):
  - Mode `babysit`, after a `code-factory:babysitter` GREEN verdict (the wait exited non-zero, the babysitter returned GREEN): write the run-log GREEN line as today; then, with `requireChecks` true, always make the foreground `checks-evidence.sh` call open-PR pass step 3 makes (recorded head from `openPRs.<PR>.headSha`, bound, Bash tool timeout above the bound), before any `merge.sh run`. The babysitter GREEN is not itself checks evidence. Exit 0 meets the checks condition. Any non-zero exit declines the PR under the existing Decline line classes (the call's output line is the detail), exit 5 as step 3 handles it. With `requireChecks` false, no call is made and the GREEN merges as today. The wait's own exit 0 GREEN (no babysitter) is unchanged: it is already evidence.
  - Add this source to Auto-merge's checks condition so it lists the babysitter-GREEN call beside the other sources.
  - The in-session walk (outside a drive pass, and a drive pass's foreground wait) continues up the stack after a declined GREEN as after any PR that does not qualify.
  - Fold the rule into every statement of the babysit GREEN merge path in `commands/manage.md`, so they agree: Mode `babysit`'s "Exit 0: GREEN ... move to the next PR up the stack" bullet, the verdict bullet "GREEN: as above (the failure had already been retried, or there were no checks)", and "On GREEN"; the Auto-merge intro ("Three callers"), the checks condition, Head pin's babysit GREEN bullet (the pin stays the recorded head); the Stale PR body bullet "Auto-merge considering a PR, babysit GREEN included"; Rebases `--in-flight` ("each GREEN merges only through Auto-merge") and its `start` bullet; and open-PR pass step 2 ("babysit's own GREEN merges it under Auto-merge"). The implementer re-runs the search for `babysit GREEN`, `babysitter GREEN`, and `GREEN` over `commands/`, `agents/`, `pipelines/`, `references/`, and `docs/` and folds every statement of the merge path it finds. Scope names the statements; the implementer rewrites them.
- `commands/init.md`, autoMerge step: the `requiredChecks` offer names each workflow as GitHub reports it in a check's `workflow` field: its `name:` when set, else its repo-relative path (`.github/workflows/<file>`), and says so, since a bare file name never matches.
- `docs/guide.md` babysitter row: it says the wait passes on existing checks and a head missing a required check does not qualify; add that a babysitter GREEN does not stand in for a required check that was skipped or failed.
- `tests/acceptance/test_checks_evidence.py`: add the case in criterion 2 (a required check `skipping` with a logged GREEN at the recorded head), next to the existing test that a logged GREEN does not shortcut a required check, reusing its helpers.
- Existing tests: no test asserts command or doc wording, so none depends on this change. Tests of script behavior (`test_checks_evidence.py` and the ci-wait test ENG-181 adds) keep their assertions.

**Out of scope:** changing `agents/babysitter.md`'s classification (its tick keeps reading `gh pr checks`; its "All required checks pass: GREEN" wording is left as is), `scripts/ci-wait.sh`, `scripts/checks-evidence.sh`, `scripts/merge.sh`; deriving required names from the workflow files; the `required-checks.sh` parser and the duplicate-key note (ENG-181).

## Diagrams

```mermaid
flowchart LR
  W[ci-wait.sh exit 1: required check skipped] -->|non-zero| B[babysitter]
  B -->|GREEN, no failed check seen| M[manage.md Mode babysit]
  M -->|requireChecks true: always, recorded head| CE[checks-evidence.sh]
  CE -->|list non-empty: ci-wait.sh with --factory| W2[ci-wait.sh]
  CE -->|exit 0 qualified / non-zero not| M
  M -->|only on exit 0| MG[merge.sh run]
```

## Acceptance criteria

Prose part: the implementer's report quotes the base prose (`commands/manage.md`, Mode `babysit` "On GREEN" and the Auto-merge checks condition, with the base SHA) and the changed prose; review treats a missing record, or base prose that already gives the corrected behavior, as a `test` finding.

- [ ] (respec 1) The decision is script behavior, covered by a test that fails if the shortcut ignores the list: with `requiredChecks: [ci]`, a `ci` check `skipping`, and a logged `#<PR> babysit: GREEN at <head>` where the recorded and current head are that head, `checks-evidence.sh` exits non-zero and prints no `qualified at` line; with `requiredChecks: []` the same log qualifies it without a `gh pr checks` call. A mutation that lets a logged GREEN shortcut a non-empty list makes the first half fail.
- [ ] (respec 1) Scenario (prose, review-checked): `requireChecks` true, `maxMergeRisk` set, `requiredChecks: [ci]`, `ci` skipped, `ci-wait.sh` exits 1, the babysitter returns GREEN. The corrected Mode `babysit` prose makes the `checks-evidence.sh` call and yields no `merge.sh run` unless it exits 0; a non-zero exit gives a Decline line. With `requiredChecks: []` or `requireChecks` false, the GREEN still merges when the other conditions hold: with an empty list the call is a no-wait shortcut and changes no outcome, and with `requireChecks` false no call is made.
- [ ] (respec 1) Every statement of the babysit GREEN merge path in `commands/manage.md` (the sites Scope lists, and any the implementer's search of `babysit GREEN` and `babysitter GREEN` finds there) gives the same rule, so a reader who loads only one of them reaches the same outcome for the first scenario.
- [ ] Scenario: a repo has `.github/workflows/ci.yml` with `name: CI` and `.github/workflows/lint.yml` with no `name:`. The corrected `commands/init.md` offers `requiredChecks` entries `CI` and `.github/workflows/lint.yml`; the base prose offers `lint.yml`, which `ci-wait.sh`'s whole match on `name` or `workflow` never satisfies.
- [ ] No doc under `docs/` or `README.md` states that a babysitter GREEN is sufficient checks evidence with `requiredChecks` set.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-29

- Underspecified: the prose-side condition "`requiredChecks` non-empty" is one the manager cannot evaluate, the decision had no test, and two babysit GREEN statements were missing from the fold list.
- Changed: the call is now unconditional with `requireChecks` true (the script decides), a test row covers the skipped-check shortcut case, the fold list adds the Mode `babysit` GREEN bullets and the Stale PR body bullet, and criteria 1 to 3 were restated (tagged).
- Stands: no branch work exists.
