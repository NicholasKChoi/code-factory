# ENG-259: ticket-lint ignores `## ` headings inside code fences

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Merging stays gated
- **Unverified assumptions**: none
- **LOC estimate**: 15 (`scripts/ticket-lint.py`: the `h2` list in `lint` and the `section` helper; a shared fence rule, no new logic beyond it)
- **Depends on**: ENG-254
- **On merge**: none
- **Source**: BACKLOG.md follow-up to ENG-254 (standalone bug)

## Context

`scripts/ticket-lint.py` `lint` builds its list of `## ` headings with `l.startswith("## ")` over every line, so a heading inside a fenced code block (an example of a Rework section quoted in a ticket body, for instance) is counted as a real history section: a fenced `## Rework 9 - ...` line on a ticket with two real Rework sections fails with "rework section numbered 9, expected 3". `scripts/graph.sh` and `scripts/verdict.py` `fence_map` already skip fenced lines, and no lint test puts a heading inside a fence, so nothing caught the gap. The same unfenced scan sits in `section` and `scope_paths` (both start lookup and end bound), so a fenced `## ` line also ends a section early, or a fenced `## Scope` line is taken as its start.

Docs: `templates/ticket.md` (the `## Rework N` and `## Re-spec N` history heading format)

## Scope

- `scripts/ticket-lint.py`: build the `h2` heading list in `lint` from non-fenced lines only, using the fence rule of `verdict.fence_map` (backtick or tilde fences of 3 or more, up to 3 spaces of indent, closed by the same character), by importing it or by an equivalent in the lint script. The Rework and Re-spec numbering, the section-count and order checks, the History-section end bound, the Open questions body bound, and the tag-range check all read `h2`, so they follow.
- `scripts/ticket-lint.py` `section` and `scope_paths` (the latter feeds the spec checks and `scripts/ticket-deps.py`): find the section start and its end bound over non-fenced lines only, so a fenced `## Scope` or `## Context` line before the real one is not taken as the start, and a fenced `## ` line does not end the body.
- Search found no unit or acceptance test that puts a heading inside a fence; the existing `tests/acceptance/test_ticket_lint_*.py` cases are unaffected and keep their assertions. Add the new cases to the nearest of those files.
- Docs and comments: the ticket template and the `ticket-lint.py` header describe heading format only; search found no statement made untrue.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] A ticket with two real `## Rework` sections and, inside a fenced code block in any section (Context, Scope, or after the real Rework sections), a `## Rework 9 - <date> (review)` line lints with no numbering error; at the base it reports "rework section numbered 9, expected 3". A test fails if fenced headings are counted.
- [ ] (respec 1) `scope_paths` returns a Scope path that follows a fenced `## ` line inside Scope, and a fenced `## Scope` line placed before the real Scope is not taken as the start (paths in the real Scope are returned; paths listed only under the fenced one are not). The same two cases hold for `section`. A test fails if either function scans unfenced lines.
- [ ] Both fence kinds are covered: a backtick fence and a tilde fence each hide a `## Rework N` line. A test fails if only one kind is skipped.
- [ ] A fenced `## Context` or `## Open questions` line does not make the "appears N times" section check fire, and a fenced `## ` line inside the Scope section does not end that section for the spec checks (the Scope paths after it are still checked).
- [ ] A real `## Rework` section whose numbering is wrong, and a real section after a closed fence, are still reported: a test fails if skipping fences also skips headings after the fence closes.
- [ ] Existing lint tests pass with their assertions unchanged.

## Open questions

none

## Re-spec 1 - 2026-12-20

- Underspecified: `scope_paths` had the same unfenced end bound as `section`, and both found the section start over unfenced lines.
- Changed: Scope names `scope_paths` and the start lookup of both; a `(respec 1)` criterion covers both cases.
- No branch work existed.
