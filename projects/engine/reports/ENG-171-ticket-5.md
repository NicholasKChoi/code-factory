# ENG-171 ticket report 5 (Re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-171-merge-pass-retries-open-prs.md

## Summary

ENG-171, "A merge pick retries open standalone PRs that qualify for Auto-merge". Bug, component scripts, risk high, standalone, no dependencies. LOC estimate went from 310 to 345. Most of the increase is manage.md prose. I folded in the one gap and the notes from spec-gate-4:

- **Gap: Mode `merge` had no log or close (decided by you).** Outside a drive, Mode `merge` now joins `run`, `drive` and `babysit`. It keeps or resumes a run log, runs `checkout.sh clean` under the lock before reconcile, and never stops for a question. It stays the session's mode, so the `then:` mode runs inside it, in the same log and under the same lock. The session closes once, in the Final summary order: `ended`, state commit and push, then `lock.sh release`. For `then: milestone <id>`, that close replaces the milestone mode's own close. Inside a drive pass, the drive's log and lock hold, and Mode `merge` opens no log, runs no clean and does not close.
- **Gap: manage.md statements added to Scope.** Six statements now name `merge`: Manager lock closing paragraph, Run log, Final summary, Commits, Question board, and the Checkouts `checkout.sh clean` paragraph. I searched `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, `scripts/`, `hooks/` and `tests/`. No other statement, script or test lists those modes.
- **Note: retro after `then: continue` (double consideration avoided).** When a drive pass reaches a due retro this way, its open-PR pass skips steps 2 to 5 for each PR that Mode `merge` already considered. It logs `open-PR: #<n> skipped (merge considered)`. Other candidates still get those steps, so no PR gets two `checks-evidence.sh` waits in one pass.
- **Note: `merge.sh decline` exit 2 (moved into the script).** A detail that ends in ` head <hex>` no longer exits 2. The script drops the detail, applies the repeat rule, prints the decline line as for an empty detail, then always prints an `issue:` line naming the PR. It exits 0. The caller logs every line the script prints. For any other non-zero exit or a denied call, the caller logs one `issue:` line quoting stderr. It logs no decline line, does not retry, and the PR stays unmerged. A repeat `merge` pick on the next pass is stated as an accepted cost.

Criteria:
- `(respec 2)` rewrites the `merge.sh decline` criterion as a script test: the detail is dropped, exit 0, the hex never reaches the printed line, and the `issue:` line prints even when the decline line is suppressed.
- A new review-checked prose criterion gives scenarios (a) to (f): `then: wait`, `then: run`, `then: milestone`, inside a drive, the retro skip, and exit 2. The implementer quotes each base and changed statement.
- The "every statement agrees" criterion now also covers the six mode-set statements.

## Diagrams

The existing component flowchart is unchanged. No new diagram was needed: the close order is a sequence in prose, not a new state machine.

## Lint

I ran `ticket-lint.py --graph --spec /home/choin/git/code-factory origin/main`. There are no errors and one warning: review-only at line 107, the "every statement agrees" criterion. It stands because it is about manage.md, retro.md and guide.md prose that no test can run, and gate 4 already accepted it. The new log-and-close criterion is also prose-only and review-checked with concrete scenarios. The lint did not flag it.

A risk-high ticket gets no self-check against items 1 to 15 and 17; spec-gate runs it. I ran the searches behind items 2, 11 and 17:
- **Tests:** no test enumerates the modes that keep a log. No existing `MergeDeclineTest` passes a detail ending in a head.
- **Docs and rule statements:** the six manage.md sites, now listed in Scope.

## Open questions

none

## Overlap

Same as before: ENG-155 and ENG-167 edit nearby manage.md prose. That is a merge-conflict risk, not throwaway work.

## Proposed docs item

None. The `Docs:` line stays `docs/guide.md` Answering questions from Discord.

## Checkouts

No scratch checkout was made. I read the code with `git show origin/main:<path>`.
