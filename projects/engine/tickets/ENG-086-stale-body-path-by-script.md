# ENG-086: Number tech-lead's stale-body files with the report counter script

- **Type**: Bug
- **Component**: agents
- **Milestone**: none
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents (`agents/tech-lead.md` stale-body save rule and report, and `commands/manage.md` Stale PR body, describe one file name format and one record for an unsaved failed rewrite); Merging stays gated (`commands/manage.md` Auto-merge must not merge a PR whose failed rewrite left no file)
- **Unverified assumptions**: none
- **LOC estimate**: 40 (agents/tech-lead.md and commands/manage.md Batch gate prose; table rows in one acceptance test)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #76; $FACTORY_DIR/discovery/standalone-2026-11-17-5.md item 1

## Context

Issue #76 (reports overwritten because the manager picked `n` by hand) is already fixed at `origin/main` for every manager-launched report: `scripts/next.sh <PROJECT_DIR> report <id> <agent> [count]` prints the next path on one counter per id, `commands/manage.md` Files requires it ("Never pick `n` by hand"), covers parallel launches of one id and one agent with the count form, stops launches on a failed call, and `tests/acceptance/test_next.py` and `test_manage_next_calls.py` pin it. The suggested `report-path.sh` that also creates the file is not needed: `next.sh report` creates nothing by design, and the manager rule (one call right before each launch) covers the race. One by-hand allocation remains: `agents/tech-lead.md`, the failed-PATCH save under "Before reporting, rewrite the body of each update PR", tells tech-lead to save the body to `$PROJECT_DIR/reports/pr-<PR number>-stale-body-<k>.md` with `<k>` "the next free number (never overwrite)". That is the same by-hand rule that failed in #76, and a stale-body file the owner has not yet resolved is an open board item, so an overwrite loses the older body.

Taking the path from `next.sh` adds a failure path: when the call fails, tech-lead writes no file. Every manager rule for a failed rewrite keys on the file (`commands/manage.md` Batch gate step 4 "handled by Stale PR body", Stale PR body "The file, not a run-log line, is the record", Auto-merge "no stale-body file exists for it"), so without a file nothing is logged and Auto-merge could merge a PR whose head moved under its old body and old Merge risk. This ticket therefore also gives an unsaved failed rewrite a run-log record that blocks Auto-merge until it is closed. The change is prompt prose plus acceptance test rows over that prose.

## Scope

- `agents/tech-lead.md`, the failed-PATCH save: replace the hand-picked `<k>` with the path `bash "${CLAUDE_PLUGIN_ROOT}/scripts/next.sh" "$PROJECT_DIR" report pr-<PR number> stale-body` prints (id `pr-<PR number>`, agent `stale-body`; the name matches the counter's `<id>-<kind>-<n>.md` form). State what tech-lead does when that call exits non-zero or prints no path: it writes no file and reports the failed PATCH with the call's exit, rather than guessing a name. Scope names no wording beyond the two fixed texts below.
- `agents/tech-lead.md`, same step: the sentence that gives the stale-body head line now follows the failed-call sentence, so its "Its" no longer points at the saved file. Replace "Its first line is" with exactly "The saved file's first line is"; the rest of that sentence (the `<!-- stale-body head: <SHA> -->` line, `<SHA>` the full SHA this run pushed, the rest of the file the complete body) stays as is.
- `agents/tech-lead.md`, the `NEEDS HUMAN REVIEW - no PRs opened` report in the same step: for each update whose rewrite failed, the report gives the saved file, or, when no file was saved, that it was not saved and the `next.sh` exit. Today it says only "with the saved file".
- `commands/manage.md` Batch gate, the record for an unsaved failed rewrite (the decision this re-spec makes; an engine-internal rule, no Auto-merge policy change):
  - Step 4's non-fast-forward handling: an update whose rewrite failed with a saved file is handled by Stale PR body as today; one tech-lead reports as not saved gets the unsaved line below, logged when tech-lead returns.
  - Stale PR body: add a third stale-body `needs-you:` line kind, keyed on the PR with the literal record key `unsaved` in the place the other kinds hold `<file>`. Its form starts `needs-you: PR #<n> body rewrite unsaved (next.sh exit <code>):`, then the owner action (replace the PR body by hand with one written for the current head, then tell the manager). Its closing line is `resolved: PR #<n> unsaved (<rewritten | superseded | merged | closed | replaced by owner>)`.
  - It is closed by: a later tech-lead report that states the PR's body was rewritten (`rewritten`); a later tech-lead run that saves a stale-body file for the PR (`superseded`; the file then is the item); the PR found merged or closed (`merged`, `closed`) by the read in the next bullet; or the owner saying, in a message or a board answer, that the body was replaced (`replaced by owner`).
  - (respec 2) The read: at each Stale PR body check point, the Batch gate entry included and with or without any stale-body file present, the manager reads `gh pr view <n> --json state` for each PR with an open `unsaved` line and closes it `merged` or `closed` with a `resolved:` line, without a PATCH. The Final summary sweep stays read-only (it reads no PR and closes only file-deleted lines), so a merge or close shows at the next check point or Auto-merge consideration.
  - The open rule and the once-per-file rule apply to it with `unsaved` as the file, so it stays open across run logs and sessions, goes under Needs you, and blocks Auto-merge (Auto-merge's existing "no `needs-you:` line is open on it" condition; its decline class is `gate`), and a later check point logs no duplicate while it is open.
  - The run-log sweep for deleted files (each check point and the Final summary) skips `unsaved` lines: no file ever exists for them, so the sweep must not close them as `deleted by owner`.
  - Fix each statement the record makes untrue: "The file, not a run-log line, is the record" and "Tech-lead saves one when a body rewrite fails" (Stale PR body), and any other Batch gate or Final summary sentence that says a failed rewrite always leaves a file. Scope names no replacement wording.
- `commands/manage.md` Stale PR body, Batch gate, and `references/` or `docs/` text that describe `<k>` as a per-PR sequence or as chosen by tech-lead: grep `stale-body` and fix each statement the shared counter makes untrue (`<k>` is now a counter shared with the PR's other reports, so it need not start at 1 or be consecutive). Readers that glob `reports/pr-*-stale-body-*.md` are unaffected.
- `tests/acceptance/test_manage_next_calls.py`: the table-of-required-text pattern. `TECH_LEAD_REQUIRED` gets rows for the counter call, the failed-call rule, the "The saved file's first line is" text, and the report's not-saved case. `REQUIRED` (or a sibling manage.md table in the same style) gets rows in the `## Batch gate` section for the unsaved line form, its closing line form, the sweep skipping `unsaved` lines, and the `gh pr view <n> --json state` read for open `unsaved` lines (respec 2). The existing moved-text tests loop over each table, so every new row is covered by them. Pre-existing rows and tests keep their assertions.
- `CHANGELOG.md`: the branch's `## Unreleased` entry covers the whole branch diff, the unsaved record included.

**Out of scope:** `scripts/report-path.sh` and any change to `next.sh` (it already counts every kind of one id, including `stale-body`); creating the file empty at allocation time; the manager's launch-prompt wording in Files; other agents' report paths (every other agent receives its path from the manager); having the manager re-run tech-lead or recover the lost body for an unsaved rewrite; `scripts/drive-loop.sh`'s work detection (an open unsaved line waits on the owner, not on a manager pass).

## Diagrams

```mermaid
flowchart LR
  TL[tech-lead] -- "failed PATCH: saved file reports/pr-n-stale-body-k.md" --> M[manager Stale PR body]
  TL -- "failed PATCH, next.sh failed: report 'not saved' + exit" --> M
  M -- "needs-you: PR #n body rewrite unsaved (open line)" --> RL[(run logs)]
  RL -- "open line blocks" --> AM[Auto-merge]
  O[owner] -- "body replaced by hand" --> M
  M -- "resolved: PR #n unsaved (...)" --> RL
```

## Acceptance criteria

- [ ] A test fails at the base: it asserts `agents/tech-lead.md` takes the stale-body path from the `next.sh ... report pr-<PR number> stale-body` call and does not hold the "next free number" rule; it passes after the change.
- [ ] A test case covers the moved-text break: the required call text placed in another section of `agents/tech-lead.md` is reported missing (as `test_an_item_moved_to_another_section_is_missing` does for manage.md), so deleting the call from the failed-PATCH step fails the test.
- [ ] `agents/tech-lead.md` states what happens when the call fails (no file written, the failed PATCH reported with the exit); the `TECH_LEAD_REQUIRED` failed-call row pins that statement (respec 2).
- [ ] (respec 1) The stale-body head sentence in `agents/tech-lead.md` reads "The saved file's first line is" and no longer "Its first line is"; a required-text row pins it.
- [ ] (respec 1) The tech-lead report rule covers a failed rewrite with no saved file (states it was not saved and gives the `next.sh` exit); a required-text row pins it.
- [ ] (respec 1) Scenario: a non-fast-forward stop where an update PR's PATCH failed and the `next.sh` call failed, so no stale-body file exists. `commands/manage.md` Batch gate makes the manager log an open `needs-you: PR #<n> body rewrite unsaved ...` line, which blocks Auto-merge of that PR until a `resolved: PR #<n> unsaved (...)` line for one of the stated closures; at the base no line is logged and Auto-merge's conditions pass. Required-text rows in the `## Batch gate` section pin the line form, the closing line form, and the sweep's skip of `unsaved` lines, and each fails when its text moves to another section.
- [ ] (respec 2) Scenario: an open `unsaved` line for a PR the owner then merged or closed by hand, at a Batch gate entry with no stale-body file present. The manager reads the PR state and logs `resolved: PR #<n> unsaved (merged)` or `(closed)` without a PATCH; the Final summary sweep closes no `unsaved` line. A required-text row in `## Batch gate` for the state read fails when its text moves to another section.
- [ ] (respec 1) No sentence in `commands/manage.md` says a failed rewrite always leaves a stale-body file or that the file is the only record of one.
- [ ] No doc under `agents/`, `commands/`, `references/`, `docs/`, or `README.md` says tech-lead picks the stale-body `<k>`, or that `<k>` counts per PR from 1.
- [ ] Pre-existing tests in `tests/acceptance/` keep their assertions.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry that states what the change does, the unsaved record included.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-17

- Underspecified: the ticket made tech-lead write no file when `next.sh` fails but left manage.md's Stale PR body and Auto-merge keyed only on the file, so an unsaved failed rewrite was invisible and Auto-merge could merge a PR with a stale body (review 4, spec gap 1); the "Its first line is" antecedent broke (review 4, blocking).
- Changed: Scope adds a PR-keyed `unsaved` stale-body `needs-you:` line under the existing open and once-per-file rules (blocks Auto-merge, closed by a rewrite, a superseding file, merge or close, or the owner), the sweep skip, the tech-lead report's not-saved case, and the fixed "The saved file's first line is" text, with required-text test rows for each.
- Still stands: commit 3b22d63 (the counter call, the failed-call rule, the `TECH_LEAD_REQUIRED` table and its tests, the CHANGELOG entry, to be extended).

## Re-spec 2 - 2026-11-17

- Underspecified: the `merged` and `closed` closures of the `unsaved` line named no check point that reads the PR, and no file exists to trigger today's per-file reads (spec gate 6); the failed-call criterion's pin was loose.
- Changed: Scope adds the `gh pr view <n> --json state` read at every check point (Batch gate entry included, file or not), the read-only Final summary sweep, a `## Batch gate` required-text row and a scenario criterion for it; the failed-call criterion names the `TECH_LEAD_REQUIRED` row.
- Still stands: commit 3b22d63 and the Re-spec 1 scope.
