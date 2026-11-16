# ENG-054 implementer 2 (Rework 1)

- Ticket: ENG-054 (Bug, prose only)
- Branch: eng-054-auto-merge-callers-not-auto-merged-line
- Tip: 5c35a1b9c55b07a696db7d865bdb0a20a21b4254 (on df1eec0)
- Base: origin/main b1028c1fa4b39c45562680d8235078b3ca7abf09 (ENG-053 integrated)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-054-auto-merge-callers-not-auto-merged-line
- Own-commit check: skipped (the checkout had no `origin/<branch>` ref; `checkout.sh task` reused it, tip unchanged at df1eec0).
- Status: needs_review

## Required fixes (all ticked in the ticket)

1. maxMergeRisk guard: Decline line and babysit On GREEN (review's text applied verbatim, plus the Scope's empty-case sentence).
2. Final summary "open" bullet: reworded verbatim.
3. Handoffs: unit is the session's run log; CHANGELOG follows.
4. Repeat rule: reopen clause added.
5. Scenarios 2, 5, 6: records below.

## Files touched

- `commands/manage.md`: Decline line guard; repeat-rule reopen clause; Final summary open bullet; Handoffs session-log unit; babysit On GREEN guard.
- `CHANGELOG.md`: Unreleased entry updated (maxMergeRisk needed, reopen clause, session run log as the handoff unit).

## Tests

Prose only; no unit tests written, no pre-existing test edited, no mutation checks, no `regress-` scratch checkout. `commands.lint`: exit 0. `commands.unit`: 71 tests, OK (18 skipped, no discord.py). `git diff --check`: clean. Codegen and build are not set.

## maxMergeRisk-empty criterion: the sentences that state it

- Auto-merge, Decline line: "**Decline line**: with `maxMergeRisk` set, every caller logs a PR that does not qualify as `needs-you: #<n> not auto-merged: <reason>`. With it empty, no PR qualifies, and no caller logs a decline line or files a handoff item for one."
- Babysit: "On GREEN, with `autoMerge.maxMergeRisk` set, merge the PR if it qualifies under Auto-merge, or log its decline per Auto-merge (Decline line) if it does not. Never merge or un-draft outside Auto-merge."
- These agree with the open-PR pass (unchanged): "no `needs-you: #<n> not auto-merged` line or handoff item."
- Base (b1028c1) babysit: "On GREEN, merge the PR if it qualifies under Auto-merge. Otherwise never merge or un-draft." It logged no decline. The guarded sentence logs none with `maxMergeRisk` empty either.

## Prose-only Bug record (base b1028c1, `commands/manage.md`)

Base quotes for scenarios 1, 3 and 4 are as in ENG-054-implementer-1.md and are unchanged. The base prose this rework touches:
- Babysit: "On GREEN, merge the PR if it qualifies under Auto-merge. Otherwise never merge or un-draft."
- Handoffs: "So in a drive pass with `questionBoard` true, everything under Needs you that the board does not already carry is filed as a `kind=handoff` item"
- Final summary: "A stale-body `needs-you:` line is listed only while open per the open rule in Stale PR body (Batch gate), after that sweep." It has no rule for decline lines and no record for "still open".
- Auto-merge: "A PR that does not qualify keeps its current state (...); list it under Needs you with the reason." It has no form and no repeat rule.

### Scenario 2 (maxMergeRisk set; babysit risk decline; push; later open-PR pass, questionBoard true)
- Base: babysit gives no line form, and nothing defines a repeat or compares reasons. A free-form line is an open `needs-you:` line, so the later pass treats it as a stop.
- Changed: babysit On GREEN (quoted above) logs a decline per Decline line, class `risk`. Decline line: "Such a line is never open ... every later Auto-merge consideration of the PR re-checks the conditions." Repeat rule: "the head SHA ... ignored, so a push alone is not a new reason. Log a decline line for a PR only when the latest decline line for that PR ... has a different class, or none exists". The class is `risk` again, so no line is logged. Handoffs files a decline only "when the session's own run log holds its `not auto-merged:` line". The babysit session's log is an earlier session's log, so no item is filed.

### Scenario 5 (still open)
- Base: names no record for "still open" and gives no repeat rule.
- Changed, Final summary: "- not open: its task row is `integrated`, whatever any run log says; or a run log holds, later than that decline line (...), a `resolved: PR #<n> <file> (merged)` or `resolved: PR #<n> <file> (closed)` line for the PR. ... - open: any other case, including a row still `in_review` or `awaiting_merge`, a reopened PR whose latest decline line is later than its `(closed)` line, and a PR closed unmerged with no such line. `checkpoint.json` `openPRs` decides neither way."
  - `integrated` row with no `resolved:` line: not listed.
  - Decline later than `(closed)`, row `in_review`: listed.
  - `(closed)` later than the decline: not listed.
  - No `openPRs` entry, row `in_review`: listed.
- Changed, repeat rule: "A `resolved: PR #<n> <file> (merged)` or `(closed)` line for the PR later than its latest decline line counts as none existing, so a PR closed and reopened logs a line on its first decline after the reopen even with the class unchanged." A PR that is declined, closed, reopened, and declined again with the same class gets a new line. That line is later than `(closed)`, so the Final summary lists it.

### Scenario 6 (handoffs, questionBoard true)
- Base: "everything under Needs you that the board does not already carry is filed". In (i), the re-listed earlier decline would be filed.
- Changed, Handoffs: "An Auto-merge decline is filed only when the session's own run log holds its `not auto-merged:` line (Auto-merge, Decline line), whichever pass of the session logged it; a decline listed under Needs you only from a line an earlier session's run log holds is not part of "everything under Needs you" here. Filing happens only at Final summary step 4, so a single-session `drive` files a decline its first pass logged at the session's end."
  - (i) The `drive once` session logs no line (same class), so the listed decline comes only from an earlier session's log: no item. A later session whose class changed logs a line and files one item, subject to the unchanged `$B list` skip.
  - (ii) A single-session `drive` logs a decline in pass 1 and ends after pass 3. Its run log holds the line, so Final summary step 4 files one item.

## Doc claims

- "Filing happens only at Final summary step 4": manage.md Final summary step 4 is the only step that files handoff items for Needs you. Handoffs says items are filed "at the step Final summary gives for it", with the separate exception for a required upgrade found while loading state, which is not a decline.
- "With it empty, no PR qualifies": Auto-merge's first condition is merge risk at or below `maxMergeRisk`. Batch gate step 5 runs only "when `REPO.md` `autoMerge.maxMergeRisk` is set". The open-PR pass skips steps 2 to 5 when it is empty.
- CHANGELOG sentences restate the manage.md text quoted above.

## Doc search

Re-ran the search for "pass that logs", "reopened and", and "not auto-merged" over commands, pipelines, agents, references, templates, and docs. No stale statement of the old Handoffs unit or the old reopen wording is left. Related hits:
- `commands/manage.md` open-PR pass "no `needs-you: #<n> not auto-merged` line or handoff item": true, and now agrees with Decline line.
- `templates/REPO.md:81` choreBudget "(not auto-merged)": describes waiting PRs, no change needed.

## Invariant check

- Merging stays gated: no new merge or un-draft path. The babysit guard narrows when Auto-merge is considered and keeps "Never merge or un-draft outside Auto-merge".
- Rules agree across agents: babysit, Decline line, Batch gate step 5, and the open-PR pass now all log nothing with `maxMergeRisk` empty. The Handoffs unit matches the CHANGELOG.
- State upgrades: not touched.

## Unverified assumptions added

None.

## Out-of-scope findings

- `docs/guide.md` does not describe the decline line (carried over from implementer 1).
- The review's non-blocking note stands: `checks-pending` for Batch gate depends on a wait bound that Auto-merge does not state. This is pre-existing.
