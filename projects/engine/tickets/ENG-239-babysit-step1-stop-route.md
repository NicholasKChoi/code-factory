# ENG-239: Route a babysitter step-1 stop report in Mode babysit

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: the manager model reads a free-text stop report that carries none of the five verdict words as the new route (only a real run shows it; no test can fake the model)
- **LOC estimate**: 8 (commands/manage.md Mode babysit verdict list; prose only)
- **Depends on**: ENG-238
- **On merge**: none
- **Source**: BACKLOG.md "(standalone bug) commands/manage.md Mode babysit has no route for a babysitter step-1 stop report"; follow-up of ENG-235 (`reports/ENG-235-review-4.md`)

## Context

`agents/babysitter.md` Tick step 1 stops with a free-text report ("PR is <state>, not babysitting", "PR is no longer a draft, not babysitting", "head SHA changed to <sha>, expected <sha>") that carries none of GREEN, PENDING, RERAN, FIXED, ESCALATE. `commands/manage.md` Mode `babysit <PR>`, "Anything else" bullet, lists routes for exactly those five verdicts, so a step-1 stop report matches no route: the manager neither ends babysitting of the PR nor restarts the wait, and the report goes nowhere (an un-drafted or moved PR, e.g. one Auto-merge un-drafted or a push moved, is left in an undefined state). This is prose only (no script, migration, or code a test can run); no test or gate catches it because no test runs the manager, and CLAUDE.md forbids tests that assert prompt wording. The route is a new bullet in the verdict list; the babysitter file is unchanged.

Docs: `docs/guide.md` (babysitter row of the agents table), `commands/manage.md` Mode: `babysit <PR>`

## Scope

- `commands/manage.md`, Mode `babysit <PR>`, the verdict list after "Anything else ... launch one `code-factory:babysitter`": add a route for a babysitter report that carries none of the five verdict words (the step-1 stop: PR not `OPEN`, no longer a draft, or head moved). The route ends babysitting of that PR for this pass: no GREEN recorded, no restart of the wait, no rework, no merge or un-draft; log one run-log line in the existing class `#<PR> babysit: <the report's text>`, add no handoff item and no `issue:`, and move to the next PR up the stack. A moved head needs no restart here, since any push that moved it restarts babysitting itself (Batch gate step 4, Rebases babysitting step). Match the style of the neighbouring bullets and the existing "ends babysitting of that PR for this pass" wording, and keep the bullet short.
- `commands/manage.md` drive-line retirement, the `ci`, `auto-merge` (`route:`) entry: its list of how babysit ends for a `ci` line (GREEN and any merge, an exit 124, a denied call, an ESCALATE) must also name the step-1 stop, so that line retires after it. Edit the statement, not a line number.
- Size budget: `test_manage_md_is_within_its_limit` in `tests/acceptance/test_load_budget.py` must pass with `MANAGE_LIMIT` left unedited and the file must end at or under it; this ticket never edits `MANAGE_LIMIT` (only a split or trim ticket may). ENG-238 sets the headroom first, so the ticket depends on it and adds no byte-offset workaround. (respec 2)
- No doc edit: a search of the docs, `agents/`, `pipelines/`, and `references/` for the verdict list found no statement a new route makes untrue.
- Existing tests: none assert Mode babysit's verdict list; `test_load_budget.py` is the only test that reads `commands/manage.md` size, and it keeps its assertion.

**Out of scope:** `agents/babysitter.md` (ENG-235 reworded step 1; its stop texts stay free text with no new verdict word); `scripts/`; whether an un-drafted PR should be babysat.

## Diagrams

Single-component change; no diagram required.

## Acceptance criteria

- [ ] Prose only: the implementer's report quotes the base Mode babysit verdict list (file and base SHA) and the changed list. Scenario: the babysitter returns "PR is no longer a draft, not babysitting" (no verdict word) for PR #N. The base list has no route for it; the changed list directs the manager to end babysitting of #N for this pass, record no GREEN, launch no further babysitter and restart no wait, log the reason, and continue up the stack. Review checks the quote against this scenario.
- [ ] Scenario "head SHA changed to <sha>, expected <sha>" and "PR is MERGED, not babysitting" take the same route; the changed list does not restart the wait or record the new SHA as `openPRs.<PR>.headSha` for them.
- [ ] (respec 1) The step-1 stop is also named among the ways babysit ends in the drive-line retirement statement for kind `ci`, so a stop before it leaves the line and a stop after it retires it (review reads the changed statement).
- [ ] The route never merges, un-drafts, or reworks the PR (Merging stays gated holds).
- [ ] (respec 1, respec 2) `commands/manage.md` stays within the size limit: `tests/acceptance/test_load_budget.py` passes with its assertions unchanged, `MANAGE_LIMIT` not edited, and `commands/manage.md` at or under it.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-15

- Underspecified: the size rule assumed the 5-byte headroom that the Depends-on limit reset removes; the log class was unnamed; the drive-line retirement list omitted the step-1 stop.
- Changed: dropped the offset/never-raise rule for an unedited-limit test criterion; named `#<PR> babysit: <text>` with no handoff item; added the retirement-list edit and a criterion (respec 1).
- Branch work: none yet.

## Re-spec 2 - 2026-12-16

- Underspecified: Depends on listed ENG-228, ENG-225, ENG-233, ENG-236, ENG-237 only because they also edit manage.md or docs/guide.md (spurious, issue #322); the headroom rule was not stated.
- Changed: Depends on is ENG-238 alone (the headroom this Scope needs); Scope and the size criterion state the at-or-under-`MANAGE_LIMIT`, never-edit-the-limit rule.
- Branch work: none yet.
