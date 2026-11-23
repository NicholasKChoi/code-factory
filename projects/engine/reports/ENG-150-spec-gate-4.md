# ENG-150 spec gate, report 4

Ticket: `tickets/ENG-150-gate-agents-write-verdict-block.md` (risk high, re-spec 2). Read at `origin/main` after fetch; ENG-151 read from its ticket file (no branch). `ticket-lint.py --graph ... --spec` exited 0 with no errors or warnings. No scratch checkout.

## Verdict: NEEDS_SPEC

## Gaps

1. **Item 5 / 13 (review word precedence unstated, and a placement conflict with ENG-151)** - `agents/review.md` Verdicts lets a review hold both blocking findings and spec gaps today, and says nothing about which word wins. ENG-151 Scope 2a makes `## Spec gaps` legal only with NEEDS_SPEC, and a Required-fixes section must be the last `##` before `## Verdict`, while ENG-150 Scope 1 puts both sections "just above `## Verdict`". A review with both findings and gaps therefore has no stated word: REQUEST_CHANGES with a Spec gaps section exits 3, and NEEDS_SPEC with Required fixes has no placement rule for the two sections. An implementer would guess. Proposed fix: state that any spec gap makes the review's word NEEDS_SPEC (the same precedence as acceptance-test and tech-lead), the blocking findings stay in the report text, and no `## Required fixes` is written on NEEDS_SPEC; or, if Required fixes may ride on NEEDS_SPEC, state that Spec gaps comes first and Required fixes is the section immediately above the block. Name the precedence in the review bullet of Scope 2.

2. **Item 13 (suite/review key rules differ from ENG-151)** - Scope 2 says suite writes `environment: ok|mismatch` "on every word" and review writes `tip: <sha reviewed>` with no word limit. ENG-151 Scope 2a requires `environment` only on PASS and FAIL (BLOCKER may omit), and `tip` on APPROVE, REQUEST_CHANGES, NEEDS_SPEC (BLOCKER may omit). A suite BLOCKER from a failed scratch checkout (suite.md step 1) has no environment to report, and a review BLOCKER before any checkout has no tip, so "every word" has the agent invent a value. The ticket's own backstop would not fire (the stricter rule passes `verdict.py`), so the guess goes unnoticed. `mechanical`, fix: in the suite line of Scope 2 change `environment:` to "on PASS and FAIL, and on BLOCKER when known"; in the review line, `tip:` is written whenever a tip was reviewed (always on APPROVE, REQUEST_CHANGES, NEEDS_SPEC). Same wording in criterion 2 if it restates it.

3. **Item 2 / 13 (criterion overclaims the rule)** - The hotspot criterion says the Spec-gaps-only-with-NEEDS_SPEC/SPEC_GAP rule means "an acceptance-test with a spec-gap failure cannot return IMPL_DEFECT, and a tech-lead with spec gaps cannot return NEEDS_HUMAN_REVIEW". ENG-151's rule only rejects an IMPL_DEFECT report that carries a Spec gaps section. An acceptance-test that classifies a spec-gap failure as impl-defect and writes Required fixes only passes `verdict.py`; classification is the agent's judgment and no script can check it. `mechanical`, fix: reword the parenthetical to the property the test pins ("an IMPL_DEFECT report cannot carry a `## Spec gaps` section, and a tech-lead NEEDS_HUMAN_REVIEW cannot"), and drop the claim that a misclassified failure cannot return the wrong word.

4. **Item 11 / 4 (gap-tag site missed)** - `agents/spec-gate.md` checklist item 6 (line 74 at base) says a standalone ticket needing a design decision "is an `owner` gap". It tells the reader how to mark a gap, so under Scope 4's search rule it is a statement of the tag. It is not in the known set. `mechanical`, fix: add `agents/spec-gate.md` Check item 6 to Scope 4's sites, naming the tag form `[owner]`. Re-run the search for the other sites: `agents/spec-gate.md` Report back (lines 127-132), `agents/ticket.md` line 217, `commands/manage.md` lines 619, 846, 877 match the ticket; the rest of the grep hits (babysitter, tech-lead 233, ticket 255/263, guide, REPO template) are not gap marks.

## Checks that passed

- Item 1: every named file and section exists at the base. Renamed-word sites match the search: `review.md` lines 3, 90, 190, 210; `tech-lead.md` 29, 62, 78, 85, 109; `manage.md` 405, 680, 1103; `docs/`, `README.md` hold none. Stale statements all in Scope: `implementer.md:159`, `docs.md:66` (Status for the manager), `manage.md` 197-198 and 1756, `common.md:270`.
- Item 2: no test reads report verdict text. `scripts/next.sh gaps` only prints a report path (test_next.py asserts paths, not content), so the "existing tests unaffected" claim stands.
- Item 3 / 8: no open questions; decisions (g) to (j) are reflected (Depends on ENG-151, `criterion: <n>:` / `new:`, stdlib scope). design/M4.md Modules table line 36 still shows `verdict.py <report>` and `parse(path)` (the design predates (g)); not this ticket's doc, see Notes.
- Item 5: ENG-151 now agrees with ENG-150 on tech-lead `pr:` (any word, OPENED requires one), suite `sha` (BLOCKER may omit), and acceptance-test `tip`; the gate 3 cross-ticket conflicts are closed. Remaining mismatch is gap 2.
- Item 9: CONTEXT.md line 34 ("Each agent's verdict words ...") exists; the On merge line replaces it, format valid.
- Item 10: `high` is right.
- Item 14: no overlap with ENG-151..156 (ENG-152/155 own the driver and Driver handoff).
- Item 16: each decision over the block (review text-only, Required-fixes and Spec-gaps presence, suite groups vs `fail:`, `pr:` form, implementer `reason`, Spec-gaps word precedence) has a named ENG-151 failing fixture, and the criterion has the implementer confirm the cases first. The manager's copying prose is covered by the manager's own `verdict.py` call. Gap 1 is the only new word-choice case with no fixture.
- Item 17: the `pr:`/`fail:` repeat exception is stated once in common.md; the unparsed rerun is scoped to eight agents in one statement (manage.md Rules, the only missing-report statement).
- Items 12, 15: not applicable.

## Notes

- design/M4.md Modules row for `scripts/verdict.py` still says `verdict.py <report>` and `parse(path) -> Verdict`; ENG-151 uses `verdict.py <agent> <report>` and `parse(path, agent)`. Update the design when convenient; the ticket agrees with ENG-151.
- Gaps 2 to 4 are mechanical and can be applied together with gap 1's one-line precedence rule.
