# ENG-054 ticket 5 (re-spec 4)

- File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-054-auto-merge-callers-not-auto-merged-line.md
- Lint: `ticket-lint.py` exit 0, no output.

## Summary

ENG-054, "Every Auto-merge caller logs a declined PR as a `not auto-merged:` line": a prose-only Bug in
commands (`commands/manage.md` and `CHANGELOG.md`). Estimate about 30 lines, Risk high. It depends on
ENG-053, which is integrated. This re-spec folds in the findings of ENG-054-review-1:

- (a) Decline lines are logged only when `autoMerge.maxMergeRisk` is set. The guard goes in the
  Auto-merge Decline line rule and in babysit's On GREEN sentence. With it empty, no caller logs a
  decline or files a handoff item for one, which matches the open-PR pass. A new `(respec 4)`
  criterion covers this; scenario 2 now says `maxMergeRisk` is set.
- (b) The Final summary wording on what counts as "open" changes to "a reopened PR whose latest
  decline line is later than its `(closed)` line". Scope also says no sentence may claim a listed case
  the rules do not produce.
- (c) Decision for Handoffs: a decline is filed as a handoff item when the session's own run log
  holds its line, whichever pass of the session logged it. It is not filed when the only line is in
  an earlier session's run log. The reason: filing happens only at Final summary step 4, which a
  single-session `drive` runs once. `drive once` and `drive-loop.sh` are unaffected. Scenario 6 now has
  two parts: (i) across sessions, and (ii) a single-session drive where pass 1 declines and pass 3 is
  terminal, which gives one item. Scope also tells the CHANGELOG to name the session's run log as the
  unit.
- (d) Decision for the reopened PR: the gap is closed, not accepted. A `resolved: PR #<n> <file>
  (merged|closed)` line later than the PR's latest decline line counts as no prior decline under the
  repeat rule. A reopened PR declined again with the same class therefore logs a new line and is
  listed. Scenario 5 is extended to cover this.

The changed criteria are tagged `(respec 4)`. `## Re-spec 4 - 2026-11-16` is appended. No Rework
section was added.

## Diagrams

None. The change stays inside one component and outside the core control loop.

## Open questions

None.

## Branch work

All of the work at df1eec0 stands. The rework adds:

- the `maxMergeRisk` guard, in Decline line and babysit On GREEN;
- the session-log unit in Handoffs and in the CHANGELOG entry;
- the reopen clause in the repeat rule;
- the new wording of the Final summary "open" bullet.

## Overlap

None. ENG-055, ENG-057, and ENG-058 are integrated, and the base already has their wording. ENG-056
depends on ENG-054 and edits the merge command, not the decline line.
