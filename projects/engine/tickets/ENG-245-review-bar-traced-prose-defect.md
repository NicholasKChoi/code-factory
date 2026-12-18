# ENG-245: Make review's Bar treat a traced defect in the diff's own prompt lines as reproduced

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none (prose only; no external behavior is relied on)
- **LOC estimate**: ~6 (prose in agents/review.md Bar; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #335; BACKLOG.md line "(standalone chore) GitHub issue #335"; discovery standalone 2026-12-17, report discovery/standalone-2026-12-17-2.md

## Context

`agents/review.md` Bar makes a defect blocking only when the reviewer "reproduces" it (a probe, an input, a trace) and calls a "suspicion you could not reproduce" a non-blocking note. For a line of prompt prose the diff adds or changes, nothing runs, so a reviewer who traces the line to a wrong behavior still files it as unreproduced; three such defects (ENG-236-review-10, ENG-239-review-8 note 2, ENG-226-review-12) shipped and came back as follow-up Bug tickets. The edit changes only what a reviewer agent does, nothing the owner sees, so it is a Chore (owner-chosen).

## Scope

- `agents/review.md`, Bar, the paragraph beginning "A defect you reproduce": state that for a line of agent, command, pipeline, or reference prose the diff adds or changes, a defect the reviewer traces (quotes the line, names the concrete input scenario a reader would hit, and says what the prose then makes the reader do wrong) counts as reproduced and is a blocking `correctness` finding, with the same `criterion: new:` fix direction and the same production-reachable-input condition as a reproduced code defect. The "suspicion you could not reproduce" note stays for a concern the reviewer cannot trace to a concrete scenario. Keep it to a few lines; the implementer words it against the surrounding paragraph.
- Searched sites: `agents/review.md` lines of the Bar are the only statement of the reproduce rule (a search of `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md` for "you reproduce" and "not reproduce" finds only that paragraph; the `agents/implementer.md` "could not reproduce" hit is about build stages and stays true). No doc, test, or comment states the rule. No test may assert this wording (CLAUDE.md).
- Run `python3 -m unittest discover -s tests/acceptance -p 'test_load_budget.py'` and the same with `-p 'test_allow_coverage.py'` before commit (CLAUDE.md).

**Out of scope:** the other Bar rules (invariant, swallowed-error, contract, and test findings), tech-lead's producer rule, spec-gate, any script, and changing how review treats code defects.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Pre-existing tests keep their assertions; `test_load_budget.py` and `test_allow_coverage.py` pass.
- [ ] The Bar paragraph names a traced defect in a prompt line the diff adds or changes as counting as reproduced, with its blocking `correctness` finding; review checks the text against the issue's three cases.
- [ ] The "suspicion you could not reproduce" non-blocking route and the production-reachable-input condition remain in the Bar.
- [ ] No INVARIANTS.md regressions

## Open questions

none
