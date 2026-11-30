# ENG-198 spec-gate 10

Base `origin/main` (read at the fetched tip). ENG-184 is integrated. `ticket-lint.py` exits 0 with only sibling-overlap warnings (ENG-187, ENG-195, ENG-202 name the same files; see Notes).

## Notes

- Grounded scope (item 1): I spot-checked the base prose the ticket quotes in `commands/manage.md`. The Rebases intro and exit bullets, the "A conflict (3) stays with the owner" sentence, the Rework in place Rebase kind, Lean Picks and Rows, Mode `merge` step 3, and Open-PR pass step 1 all match. So do `agents/rebase.md` (Inputs, Cascade, Bookkeeping), `docs/guide.md` lines 151 and 290, `README.md` line 49, and the `agents/rebase.md` front-matter description.
- Criterion "The statements of the rule ... (`agents/implementer.md`, `agents/docs.md`)": neither file states "never rebases a branch with an open PR" at the base. Only `manage.md` does. Both files gain the merge step as new prose, so this criterion checks new prose. The wording is slightly off but harmless.
- `agents/tech-lead.md` lines 103-104 and 119 ("only the rebase step force-pushes"; a plain push suffices after a rebase moves `origin/<branch>`) stay true. The merge case pushes without force and the manager re-syncs the task after it. No edit needed.
- The decision "branch holds a merge commit -> merge form, else `rebase.sh`" is mechanical, but it lives in prose with review-only criteria. Risk is `standard`, so I do not hold it to item 16. Scenario E is where the real bug sits. A small script such as `rev-list --merges` with a test would be stronger, but the ticket scopes no script, so I did not raise it.
- Sibling overlap with ENG-187, ENG-195, and ENG-202 on `commands/manage.md`, `docs/guide.md`, `README.md`, `templates/REPO.md`, and `commands/upgrade.md`: these are prose edits in different sections, so they can run in parallel. Expect textual rebase conflicts.
- Risk `standard` is right. No `criticalPaths` symbol is touched, and the `REPO.md` strongModelTriggers check found none that applies.
- Item 17 (rule exceptions): the ticket lists and edits every statement I found. These are `manage.md` Rework in place, the Rebases intro and last paragraph, and Lean Picks and Rows. They also include Mode `merge` step 3, Open-PR pass step 1, `run` step 0.5, the README sentence, the guide's `PR` row and `rebase` row, and the `agents/rebase.md` description. I found no unlisted site. `manage.md` line 251 ("a standalone PR behind the base") is a list of Rebases callers and stays true.

## Spec gaps

- Scope Outcomes bullet on the `behind:` line, and Lean bullet - the dedupe rule and the Lean deferral contradict each other, and the log line's content is unspecified. The base rule (`run` step 0.5) skips a PR whose latest `behind:` line has a non-zero exit at the current base tip, and exit 3 is non-zero. The ticket says a lean pass that defers the launch has the PR "called again by the next pass ... even at the same base tip", and also says a line "shows no push" when `rebase.sh` exited non-zero. As written, the exit-3 line logged before a deferred launch blocks the retry. An exit-3 line followed by a successful agent push is also ambiguous. The implementer would have to guess how a line records agent outcomes (pushed, aborted, failed, deferred) and for the merge form (no exit code). Proposed fix: state the line format and the dedupe key. For example, the line records the call's exit (or `merge` for the merge form) plus the agent outcome. Only a failed or no-outcome result at the current base tip blocks a retry. A deferred launch, a pushed result, and an aborted result do not. The aborted case is already excluded because the row leaves `in_review`. Add a criterion to Scenario F covering the deferred case.

## Verdict

verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=0
