# ENG-190: A babysitter GREEN must not meet the checks condition for a skipped required check

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: medium
- **Risk**: high
- **Invariants**: Merging stays gated; Rules agree across agents; Plugin paths stay portable
- **Unverified assumptions**: `gh pr checks --json name,workflow,bucket` reports a workflow file with no `name:` under its repo-relative path (`.github/workflows/<file>`) in the `workflow` field, never the bare file name; the ticket's init offer rests on it, and the acceptance tests stub `gh`
- **LOC estimate**: 30 (prose only: `commands/manage.md` Mode `babysit` GREEN handling and the Auto-merge checks condition and Head pin statements ~20; `commands/init.md` workflow-name offer ~3; `docs/guide.md` babysitter row ~2)
- **Depends on**: ENG-181
- **On merge**: none
- **Source**: BACKLOG.md item "a babysitter GREEN after `ci-wait.sh` exits 1 for a skipped required check is still recorded as GREEN" (review ENG-181-review-6, non-blocking notes)

## Context

This change is prose only. With `autoMerge.requiredChecks` set, `scripts/ci-wait.sh` exits 1 for a required check that is `skipping`, `fail`, or `cancel`; Mode `babysit` in `commands/manage.md` then launches `code-factory:babysitter`, whose tick (`agents/babysitter.md` step 2) reads `gh pr checks` without the required names, sees no failed check, and returns GREEN, and Mode `babysit` records `#<PR> babysit: GREEN at <SHA>` and says "On GREEN ... merge the PR ... if it qualifies under Auto-merge". Auto-merge's checks condition (with `requireChecks` true) lists only three sources (a `ci-wait.sh` exit 0, a drive pass's foreground `checks-evidence.sh` exit 0, the open-PR pass's own call) and none of them is a babysitter GREEN, while Head pin and Rebases `--in-flight` name "babysit GREEN" as a caller that merges, so the in-session walk's reading of a GREEN that followed a non-zero wait is undefined and can feed a PR whose required check never passed to `merge.sh`. The open-PR pass is not affected: `scripts/checks-evidence.sh` ignores a logged GREEN when `requiredChecks` is non-empty.

The second defect is in `commands/init.md` (autoMerge step, `requiredChecks` offer): it offers each workflow's `name:`, "else its file name", but GitHub names a workflow with no `name:` by its path, so a bare file name never matches the `name` or `workflow` field and the wait polls to its bound.

Docs: `commands/manage.md` Mode `babysit`, Auto-merge (conditions, Head pin), `commands/init.md` autoMerge step, `docs/guide.md` babysitter row

## Scope

Both changes are prose; the decision stays in code that already has tests for both branches: `scripts/checks-evidence.sh` (a logged GREEN counts only with an empty list; with a non-empty list it runs `ci-wait.sh`) and `scripts/ci-wait.sh` (a skipped required check exits 1), covered by `tests/acceptance/test_checks_evidence.py` and the `ci-wait.sh` acceptance test ENG-181 adds. No script changes.

- `commands/manage.md`, Mode `babysit` and Auto-merge, written against the end state ENG-181 leaves (the `--factory`/`--bound` call, exit 5 and 124 handling, the four-source checks condition):
  - State, in Mode `babysit` "On GREEN" and in Auto-merge's checks condition, what a babysitter GREEN is worth as checks evidence. With `requireChecks` true and `autoMerge.requiredChecks` non-empty, a babysitter GREEN returned after a wait that exited non-zero is not checks evidence; the PR's checks condition is then decided by the same foreground `checks-evidence.sh` call open-PR pass step 3 makes (recorded head, bound, 6-minute Bash timeout), and a non-zero exit declines the PR under the existing Decline line classes (the call's output line is the detail), exit 5 as step 3 handles it. With `requiredChecks` empty or `requireChecks` false, nothing changes: the GREEN merges as it does today, with no extra call.
  - The in-session walk (outside a drive pass, and a drive pass's foreground wait) continues up the stack after a declined GREEN as after any PR that does not qualify; the run-log GREEN line is still written.
  - Fold the new rule into every statement that names babysit GREEN as a merge caller or evidence, so they agree: the Auto-merge intro ("Three callers"), the checks condition, Head pin's babysit GREEN bullet (the pin stays the recorded head), Rebases `--in-flight` ("each GREEN merges only through Auto-merge"), and the open-PR pass's skip-in-flight step ("babysit's own GREEN merges it under Auto-merge"). A search of `commands/`, `agents/`, `pipelines/`, `references/`, and `docs/` for `babysit GREEN` and `GREEN` found these sites; Scope names the statements, the implementer rewrites them.
- `commands/init.md`, autoMerge step: the `requiredChecks` offer names each workflow as GitHub reports it in a check's `workflow` field: its `name:` when set, else its repo-relative path (`.github/workflows/<file>`), and says so, since a bare file name never matches.
- `docs/guide.md` babysitter row: it says the wait passes on existing checks and a head missing a required check does not qualify; add that a babysitter GREEN does not stand in for a required check that was skipped or failed.
- Existing tests: unaffected. A search of `tests/` for `babysit: GREEN`, `requiredChecks`, and `file name` found only `tests/acceptance/test_checks_evidence.py` and the `ci-wait.sh` acceptance test ENG-181 adds, which pin script behavior this ticket does not change; no test asserts command wording.

**Out of scope:** changing `agents/babysitter.md`'s classification (its tick keeps reading `gh pr checks`), `scripts/ci-wait.sh`, `scripts/checks-evidence.sh`, `scripts/merge.sh`; deriving required names from the workflow files; the `required-checks.sh` parser and the duplicate-key note (ENG-181).

## Diagrams

```mermaid
flowchart LR
  W[ci-wait.sh exit 1: required check skipped] -->|non-zero| B[babysitter]
  B -->|GREEN, no failed check seen| M[manage.md Mode babysit]
  M -->|requiredChecks non-empty: re-judge, recorded head| CE[checks-evidence.sh]
  CE -->|ci-wait.sh with --factory| W2[ci-wait.sh]
  CE -->|exit 0 qualified / non-zero not| M
  M -->|only on exit 0| MG[merge.sh run]
```

## Acceptance criteria

Prose-only fix: the implementer's report quotes the base prose (`commands/manage.md`, Mode `babysit` "On GREEN" and the Auto-merge checks condition, with the base SHA) and the changed prose; review treats a missing record, or base prose that already gives the corrected behavior, as a `test` finding.

- [ ] Scenario: `requireChecks` true, `maxMergeRisk` set, `requiredChecks: [ci]`, `ci` skipped on the head, `ci-wait.sh` exits 1, the babysitter returns GREEN. The corrected Mode `babysit` and Auto-merge prose yields no `merge.sh run` call on that GREEN unless a `checks-evidence.sh` call for the PR exits 0, and a non-zero exit gives a Decline line; the base prose says to merge on GREEN and does not say what evidence meets the checks condition.
- [ ] Scenario: `requiredChecks: []`, a flaky check failed, the babysitter reran it and a later tick returns GREEN. The corrected prose still merges on that GREEN (when the other conditions hold) with no added `checks-evidence.sh` call; likewise with `requireChecks` false.
- [ ] Every statement of the babysit GREEN merge path in `commands/manage.md` (the Auto-merge intro, the checks condition, Head pin, Rebases `--in-flight`, open-PR pass step 2) gives the same rule, so a reader who loads only one of them reaches the same outcome for the first scenario.
- [ ] Scenario: a repo has `.github/workflows/ci.yml` with `name: CI` and `.github/workflows/lint.yml` with no `name:`. The corrected `commands/init.md` offers `requiredChecks` entries `CI` and `.github/workflows/lint.yml`; the base prose offers `lint.yml`, which `ci-wait.sh`'s whole match on `name` or `workflow` never satisfies.
- [ ] No doc under `docs/` or `README.md` states that a babysitter GREEN is sufficient checks evidence with `requiredChecks` set.
- [ ] No INVARIANTS.md regressions

## Open questions

none
