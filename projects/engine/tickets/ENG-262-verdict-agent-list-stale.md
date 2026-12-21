# ENG-262: Name babysitter and rebase among the agents that write a verdict block

- **Type**: Chore
- **Component**: references
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 10 (two prose passages in `references/common.md` Verdict block, one in `commands/manage.md` Rules)
- **Depends on**: ENG-261
- **On merge**: none
- **Source**: BACKLOG.md item "eight-agent verdict list is stale" (discovery docs 2026-12-21, `discovery/docs-2026-12-21-1.md` item 1)

## Context

`scripts/verdict.py` lists ten agents with verdict words, adding `babysitter` and `rebase` (`agents/babysitter.md` and `agents/rebase.md` end their reports with a `## Verdict` block). `references/common.md` "Verdict block" and `commands/manage.md` Rules (missing-output rule) still say eight agents and name only the original eight, so a reader follows a list that excludes two agents that write a block. This changes no behavior: the two passages are descriptions of which agents write a block.

## Scope

Prompt text only; no script, test assertion, or runtime behavior changes.

1. `references/common.md`, Verdict block: the opening paragraph ("Spec-gate, ticket, ... and tech-lead end their report with a verdict block; no other agent writes one") must name babysitter and rebase too, and the cross-field-rules bullet ("For these eight agents the manager continues ...") must stop saying "eight". The common.md Reports section says the manager continues a block-less agent only when this session launched it; the implementer reads how `scripts/babysit.py`, `scripts/rebases.py`, `references/manage/prs.md` (`continue rebase`) and `agents/babysitter.md` / `agents/rebase.md` actually handle an unparsed report, and words the bullet so it is true for those two agents (do not extend a rule to them that their scripts do not apply). The bullet's closing sentence ("Other agents write no block, and only the missing-output rule applies to them") also goes stale with the list and is edited here too. (respec 1)
2. `commands/manage.md`, Rules, the missing-output bullet ("For the eight agents that write a verdict block (...)"): the count and parenthesised list become the agents `scripts/verdict.py` lists, worded size-neutrally (prefer pointing at `scripts/verdict.py` WORDS over repeating ten names). The edited file must not be larger in bytes than at the base.
3. `commands/manage.md`, the context-cost paragraph that begins "Delegate reads of PRs": the sentence "Route a gate agent's return (spec-gate, ..., tech-lead) by its report's `## Verdict` block ... Route every other agent by its summary" lists only the original eight. Make its list match `scripts/verdict.py` WORDS, worded size-neutrally (point at WORDS rather than naming ten agents), with no change to how any agent is routed. It counts toward the byte-size rule of item 2. (respec 1)
4. Search `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, and `scripts/verdict.py` docstrings for other statements of the agent count or list ("eight", "no other agent writes one", "gate agent" in the `verdict.py` header). Found at the base: the passages in items 1 to 3 and the `scripts/verdict.py` header sentence "a gate agent's report"; the implementer fixes any other site that states the list as eight or as excluding the two, and records the search. `agents/*.md` closing "unparsed-report message" paragraphs exist for the original eight; whether babysitter and rebase need them is out of scope.
5. Tests: a search over `tests/` found none that pins this wording (and CLAUDE.md forbids one); `tests/acceptance/test_load_budget.py` caps `commands/manage.md` and is the only test the edit can affect.

**Out of scope:** changing which agents the manager runs `verdict.py` on or how babysitter/rebase reports are continued; `docs/guide.md` (a sibling docs ticket covers it); `scripts/verdict.py` behavior.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `references/common.md` Verdict block names babysitter and rebase among the agents that write a verdict block and no longer states a count of eight (review reads the section against `scripts/verdict.py` WORDS).
- [ ] The `references/common.md` bullet on the manager continuing a block-less report is true for babysitter and rebase as `scripts/babysit.py`, `scripts/rebases.py`, and `references/manage/prs.md` handle them (review reads it against those files).
- [ ] `commands/manage.md` no longer says "eight agents", and both its Rules missing-output bullet and its gate-agent routing sentence name the agents `scripts/verdict.py` WORDS lists (respec 1); the file's byte size is at or below its size at the base.
- [ ] `python3 -m unittest discover -s tests/acceptance -p 'test_load_budget.py'` and the same command with `-p 'test_allow_coverage.py'` pass, and no test assertion is edited (pre-existing tests keep their assertions).
- [ ] No doc or prompt under `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, or `README.md` states the verdict-writing agents as eight or as a list omitting babysitter and rebase, including the common.md "Other agents write no block" sentence and the manage.md routing sentence (the implementer records the search). (respec 1)
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-21

- Underspecified: Scope listed two sites and missed the manage.md gate-agent routing sentence and common.md's closing "Other agents write no block" sentence, which go stale the same way.
- Changed: both added to Scope (items 1 and 3) and to the criteria on manage.md and the search; Scope search renumbered.
- No branch work exists yet.
