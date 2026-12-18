# ENG-243: Make Mode babysit's quiet no-verdict route match only the babysitter's three step-1 stop reports

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none (prose only; no external behavior is relied on)
- **LOC estimate**: ~10 (prose in commands/manage.md Mode `babysit` and agents/babysitter.md; no code)
- **Depends on**: ENG-242
- **On merge**: none
- **Source**: BACKLOG.md "[follow-up ENG-239]" (babysitter step-1 stop wording)

## Context

`commands/manage.md` Mode `babysit` ends babysitting quietly (no handoff item, no `issue:`) on "No verdict word", so a garbled or empty babysitter report that carries no verdict word is treated as the benign step-1 stop and the PR silently drops out of babysitting. `agents/babysitter.md` also lists only GREEN, PENDING, RERAN, FIXED, and ESCALATE in its `description`, so the step-1 stop report is not named where the manager's reader looks for the agent's outputs.

This fix is prose only: no script or code changes. Root cause: the manager route keys on the absence of a verdict word, not on the three stop texts that `agents/babysitter.md` Tick step 1 defines ("PR is <state>, not babysitting", "PR is no longer a draft, not babysitting", "head SHA changed to <sha>, expected <sha>"). Nothing tests prompt wording (CLAUDE.md), so no gate caught it. Other sites with the same pattern: `commands/manage.md` line mentioning "a step-1 stop report" in the retire list of the `ci` route (it names the case, not the match rule, and stays true).

Docs: `commands/manage.md` Mode `babysit` (the "No verdict word" bullet), `agents/babysitter.md` Tick

## Scope

- `commands/manage.md` Mode `babysit`, the "No verdict word" bullet under the babysitter verdicts (the only site that states the match rule): the quiet route applies only when the report has no verdict word and its text is one of the babysitter's three step-1 stop texts (not `OPEN`, no longer a draft, head SHA changed). A report with no verdict word that matches none of them is a malformed report: handle it as the Rules section's missing-output case (rerun the babysitter once with the same inputs, log an `issue:`; when the rerun is also malformed, stop that step and put it under Needs you), not as a quiet end. State the match as the three cases, not exact wording, so the babysitter's `<state>` and `<sha>` placeholders still match. Keep it to a few lines: `manage.md` is capped by `tests/acceptance/test_load_budget.py` `MANAGE_LIMIT`; this ticket does not edit the limit or the test.
- `agents/babysitter.md`: the frontmatter `description` (it returns GREEN, PENDING, RERAN, FIXED, or ESCALATE) names the step-1 stop report as a fifth output with no verdict word. Keep Tick step 1's texts unchanged so the manager's match still holds, and the Report back section may say that a stop report carries no verdict word.
- Searched sites: `commands/manage.md` Mode `babysit` "No verdict word" bullet (edit), `agents/babysitter.md` description (edit); the `ci` route's retire list names "a step-1 stop report" and stays true; `docs/guide.md` babysitter row describes classifying red CI and names no verdict list, so it stays true; no test pins this wording (CLAUDE.md forbids one). ENG-242 edits `manage.md` Mode `run` step 0.5, a different section; Depends on ENG-242 only because both edit the hub file `manage.md` and the load budget is shared.

**Out of scope:** changing the babysitter's step-1 stop texts, adding a verdict word for the stop, any script that parses the babysitter report, `MANAGE_LIMIT`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Prose-only scenario, garbled report: the babysitter returns a report with no verdict word whose text is not one of the three step-1 stop cases (for example truncated output, or text about an unrelated failure). The corrected Mode `babysit` tells the manager to handle it as a missing report (one rerun, an `issue:` logged, Needs you if the rerun is also malformed) and not to end babysitting quietly; the base prose ends it quietly on any verdict-less report. The implementer's report quotes the base prose (file and base SHA) and the changed prose.
- [ ] Prose-only scenario, real stop: the babysitter reports "PR is no longer a draft, not babysitting" (or either other step-1 text). The corrected Mode `babysit` still ends babysitting of that PR quietly (no GREEN, no further babysitter, no handoff item, no `issue:`), as the base does.
- [ ] `agents/babysitter.md` `description` names the step-1 stop report alongside the five verdict words; review checks it against Tick step 1.
- [ ] `manage.md` stays at or under `MANAGE_LIMIT` (`python3 -m unittest discover -s tests/acceptance -p 'test_load_budget.py'` passes) and `test_allow_coverage.py` passes.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-17

- Depends on listed ENG-244, which Scope never justified (it touches no file this ticket edits).
- Dropped ENG-244; kept ENG-242 (shared manage.md and load budget). No criteria changed.
- No branch work exists yet.
