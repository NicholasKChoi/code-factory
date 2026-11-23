# ENG-150 ticket agent, report 2 (Re-spec 1)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-150-gate-agents-write-verdict-block.md`
(243 lines). Read at `origin/main` after fetch. No scratch checkout was made.

## Summary

ENG-150 "Gate agents end their reports with a verdict block, Required fixes, and Spec gaps",
component agents, high risk, about 150 prose lines, now **Depends on ENG-151**. Folded in:

- Gap 1 (owner decision (g)): `references/common.md` Reports states the self-check once:
  `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/verdict.py <agent> <report path>` alone in its own Bash call.
  Exit 0 means return. Exit 3 means fix the report for the stderr reason and rerun. Exit 2 or a failed
  call means no loop: return and name the failure. Each of the eight agents' Report sections points
  at it. The manager's Rules use the same call to decide "unparsed". The Untested-hotspots criterion
  now names the `tests/acceptance/test_verdict.py` cases (ENG-151) that must fail on each cross-field
  break, and the implementer returns `needs_spec` if a case is missing. If a Scope line and the
  integrated `verdict.py` header disagree, the implementer also returns `needs_spec`.
- Decision (h): items use `criterion: <n>: <text>` / `criterion: new: <text>`. In manage.md Rework in
  place, each such line replaces item n in place or appends one, tagged `(rework N)`.
- Gap 2: the unparsed-report rerun applies only to the eight block-writing agents. Every other agent
  keeps the missing-output rule. This is a new criterion. The search found manage.md Rules as the only
  statement of the rule.
- Gap 3: tech-lead keeps listing every pushed branch, with SHA, new/update, and body state, in the
  text above the block. manage.md reads the word and the `pr:` heads from the block, and reads Record
  origin's tip and Stale PR body inputs from that text. The non-fast-forward scenario now covers a
  pushed new branch that has no PR.
- Gap 4: Rework copies `## Required fixes` items verbatim only for review, acceptance-test, and suite
  bounces. For a suite bounce it copies only that task's group items, without the `### <task id>`
  heading, under `### Required fixes`. Tech-lead, babysit, owner, and rebase build the checklist as
  they do today.
- Gap 5: the gap-tag criterion and Scope 4 now cover only statements that mark or read a spec-gate
  gap. Open-question `owner`/`designer` marks and other uses of the words are excluded.

Criteria with the `(respec 1)` tag: 1, 2, 5, 6, 8, 9 (new), 10, 11. Diagram: the cross-component
flowchart is updated with the agent self-check edge and the manager's unparsed check through
`verdict.py`.

## Lint

`ticket-lint.py --graph TASK-GRAPH.md --spec /home/choin/git/code-factory origin/main <ticket>`: the
first run reported 4 path errors, because `verdict.py` does not exist at the base. The fix was to mark
those lines as new in ENG-151. The second run exits 0 with no output. The self-check does not apply
because the ticket is `high` (spec-gate runs it).

## Open questions

none

## Overlap and coordination

- The ticket depends on ENG-151's re-spec, which runs in parallel. That re-spec must add these checks,
  each with a test case: review `text-only:` presence and its agreement with `(text)` items; a
  Required-fixes item on REQUEST_CHANGES/IMPL_DEFECT; a Spec-gaps item on NEEDS_SPEC/SPEC_GAP; suite
  `### <task id>` groups that match the stale-test/impl-defect `fail:` lines; the `pr:` line form; and
  `reason:` on implementer/docs words other than needs_review. ENG-151 must also define the `(text)`
  mark form in Required-fixes items, add the `allow.sh` rule, and use exit 3 for a cross-field failure.
  If ENG-151 differs on any of these, ENG-150's implementer returns `needs_spec`, as stated in the
  ticket.
- ENG-151's Out of scope currently says "no prompt calls `verdict.py` in M4" and "an allow rule"
  (none). Decision (g) makes both untrue, and ENG-151's re-spec must drop them.
- No other overlap. ENG-154 depends on ENG-150 and is unaffected.
