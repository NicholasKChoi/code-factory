# ENG-049 ticket 3 (re-spec 2)

- File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-049-retro-pick-reconciles-open-prs.md
- Lint: `ticket-lint.py` exit 0, no errors.

## Summary

ENG-049, "Reconcile and auto-merge open standalone and docs PRs before a terminal retro pick". Type Bug, component commands, Risk high, size about 70 prose lines (up from 60), no dependencies. I folded in all three items from review 1:

- **Checks evidence (finding 1).** The PR's current head is now its `headRefOid` from `gh pr view --json headRefOid`, read in the pass. A logged babysit GREEN counts only when that SHA equals the recorded head and a run log holds a GREEN line at that SHA. Otherwise the bounded `ci-wait.sh` run is the only source.
- **Needs-you lines (finding 2).** A candidate that does not qualify is logged as `needs-you: #<n> not auto-merged: <reason>`. That form is never an open line, so a later Auto-merge checks the conditions again instead of being blocked by it.
- **`babysit: false` gap (option a).** The pass runs `ci-wait.sh` only when `REPO.md` `babysit` is true. With `babysit` false, a candidate that has no logged GREEN at its current head does not qualify and is listed under Needs you. The "never watches CI on its own" sentence in manage.md and the `templates/REPO.md` comment stay unchanged and true.

Other changes:

- The sweep now also covers `templates/` and statements about when the factory watches CI.
- The `pipelines/retro.md` wording is now conditional on there being open PRs (a non-blocking note from review 1).
- Unverified assumptions now includes the `headRefOid` behavior.
- The babysit GREEN line still names the PR and a SHA. Which SHA it logs is left to the implementer, because the comparison at read time makes either choice safe.

Criteria: 4 and 5 changed, 11 changed, and 2 added (the babysit-false rule and the `not auto-merged:` line is not open). All are tagged `(respec 2)`.

I appended `## Re-spec 2 - 2026-11-15`. I also appended `## Rework 1 - 2026-11-15 (review)` with the findings (file:line on tip ffe20c6) and a Required-fixes checklist of five items, plus one optional item (`$L phase` naming).

## Diagrams

The read/act/record flowchart is kept. It is updated with the `headRefOid` read, the two checks sources (`ci-wait.sh` only when `babysit` is true), and the `not auto-merged` Needs-you line.

## Branch work that stands

The work at ffe20c6 stands. The rework edits the open-PR pass's checks bullet, its step 3 gates bullet, and its step 5, plus the `pipelines/retro.md` line, the sweep, and the CHANGELOG.

## Open questions

none

## Overlap

None with open tickets. Out of scope and noted, as review 1 did: a pre-existing gap where Auto-merge's "no `needs-you:` line is open" rule has no closure for lines other than stale-body ones, which also affects babysit GREEN in later sessions. It is a backlog candidate.

## Checkouts

No scratch checkout was made. I read the branch in its task checkout through git and the base through `git show origin/main:`.
