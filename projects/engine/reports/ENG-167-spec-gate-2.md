# ENG-167 spec gate 2

Verdict: NEEDS_SPEC

Lint (ticket-lint.py): 0 errors, 1 warning (open-question). I judged it under item 3: the open question is
an edge follow-up (milestone PRs that are never rebased) and does not decide main-path behavior, so it is
fine.

## Gaps

1. **Untested hotspots (item 16, Risk high)** - owner-free, not mechanical. Every decision the ticket adds
   lives in prose that no test runs, and the only trace criterion is "a reviewer can trace each restart
   decision to a sentence". That is a criterion met by reading, and tech-lead returns NEEDS_SPEC for it.
   The hotspots are:
   - which child the walk starts at: the lowest pushed child, once per stack;
   - no second walk on a PR already being walked: the babysitter FIXED path, the Batch gate start, and
     the single-session open-PR pass skip;
   - the Head pin, which is the recorded `headSha` the rebase wrote, so a merge can only use a head that
     was waited on;
   - the foreground `checks-evidence.sh` call in a drive pass, since a background wait is killed when the
     pass ends;
   - the merge itself, which a revert does not undo.

   Proposed fix: move the decision into a script the prose calls. The natural place is `scripts/rebase.sh`
   or a small new script that reads the `pushed <child> <sha> from <old>` lines and prints the babysit
   start (lowest pushed child and its sha), or nothing. Give it acceptance tests in
   `tests/acceptance/`: a stack of two or more pushed children, a single child, and `babysit` false.
   Criteria then name those tests, and the prose is one call. Otherwise re-split the ticket so the
   guarded part is code.

2. **Grounded scope / correct as written (items 1 and 13)** - the ticket's cause is partly wrong at the
   base, and Scope defers the decision to the implementer.
   - `commands/manage.md` Auto-merge exit 0 already reads "rebase the open PRs above it (Rebases, the
     Auto-merge caller) and wait on the next PR's checks before merging it; its pin is the
     `openPRs.<PR>.headSha` Rebases recorded". Mode `babysit` GREEN also says "move to the next PR up the
     stack". So Context's claim that the Auto-merge caller leaves the rebased PR unconsidered is untrue
     whenever the merge came from Batch gate step 5 or babysit GREEN. The real hole is narrower. The
     candidates are: a merge whose walk ended (exit 124, a denied call, or a drive pass that ended); the
     tech-lead update push with children outside the batch; and the rebase-agent path.
   - Scope says "every caller whose pushed children no babysit walk is already about to cover" without
     naming them.
   - Proposed fix: add a table with one row per Rebases caller (tech-lead update push, babysitter FIXED,
     Auto-merge exit 0 via script and via rebase agent, base-behind). Each row says "starts the walk" or
     "its walk already covers it", and says why. Use that table as the source for the acceptance
     criterion that each caller states whether it starts babysitting.

3. **Rule exceptions (item 17)** - the ticket adds "must not start a second walk on a PR already being
   walked" and "launch no agent" changes, but names only some statements of the rule. I searched
   `commands/manage.md`. Statements of when babysitting starts, or of what Rebases launches or does after
   exit 0, that the ticket must also list (mechanical, add to Scope):
   - Mode `drive` (about line 1074): "start babysitting for each batch that opens or updates PRs".
   - Batch gate step 4 (about lines 1424-1434): both the no-blockers and the non-fast-forward paths.
   - Auto-merge exit 0 bullet (about line 1520): "wait on the next PR's checks".
   - Open-PR pass step 2 (about line 1165), "Skip in-flight babysitting": a restarted walk is a new
     in-flight case in a single session.
   - Mode `babysit` intro (about line 1686: "the restart from an update push") and the ESCALATE bullet
     (about line 1729).
   - Rebases "exit 0 ... launch no agent" and the "record ... on every exit, before any launch" sentence.
   - `docs/guide.md` PR row (line 150). It already appears in the ticket.
   - `scripts/pass-context.sh` header (lines 14-17) lists the Rebases step as a point where no context
     check is made. That is still true, but confirm it, because a restarted walk now follows Rebases.

4. **Testable criteria / docs (items 2 and 11)** - the Chore budget bullet is in Scope with "make no count
   change", so the edit has no required content. "Either merges or stays counted for a stated reason"
   names no sentence to change. Either drop the bullet from Scope, or state the content the bullet
   gains. Dropping it looks right: the bullet already counts only rows "whose PR does not qualify for
   Auto-merge", so nothing becomes untrue.

5. **Docs (CLAUDE.md house rule)** - mechanical. Scope has no `CHANGELOG.md` `## Unreleased` entry, which
   CLAUDE.md requires for each change. Add it to Scope.

6. **Testable criteria (item 2)** - mechanical. The first criterion's "the base prose ends after
   recording and starts nothing" is a statement about the base, so no test or reviewer can fail it. State
   only the end state (the corrected Rebases prose starts babysitting at B on the recorded head). Also
   drop "the implementer's report quotes the base prose" as a criterion.

## Notes

- Evidence run logs were not re-verified here; they are cited as the origin of the report only.
- The owner question about reconsidering `in_review` milestone PRs is an edge follow-up. Keeping it is
  fine because the ticket says what happens meanwhile.
