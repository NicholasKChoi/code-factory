# ENG-150 spec gate, report 3

Ticket: `tickets/ENG-150-gate-agents-write-verdict-block.md` (risk high, re-spec 1). Read at `origin/main` after fetch; ENG-151 read from its ticket file (no branch). `ticket-lint.py --graph ... --spec` exited 0, no errors or warnings. No scratch checkout.

## Verdict: NEEDS_SPEC

## Gaps

1. **Item 5 / 13 (contract mismatch with the dependency, tech-lead `pr:`)** - ENG-150 Scope 2 and the non-fast-forward scenario have tech-lead write `pr:` lines "on any word", including `NEEDS_HUMAN_REVIEW` with one `pr:` line. ENG-151 Scope 2a says "OPENED requires at least one `pr:`; other words have none", so `verdict.py tech-lead` exits 3 on exactly the report the scenario requires, and the agent's self-check would loop until it drops the line the manager needs for the recorded head. The ticket's own guard ("implementer returns `needs_spec`") would fire on the first run; the conflict is knowable now. design/M4.md Contracts says "one `pr:` ... per pushed PR" with no word limit, so ENG-151's rule is the wrong one. Proposed fix: change ENG-151 Scope 2a (and its failing-fixture list: "tech-lead NEEDS_HUMAN_REVIEW with a `pr:`" must go; add a parsed fixture for NEEDS_HUMAN_REVIEW with a `pr:`) so `pr:` is required only for OPENED and allowed on NEEDS_HUMAN_REVIEW/NEEDS_SPEC, and none on NOT_LINEAR/EMPTY (nothing pushed). This is an edit to ENG-151, then ENG-150 stays as is. `owner`-free but cross-ticket, so not mechanical.

2. **Item 5 / 13 (contract mismatch with the dependency, suite `sha:`)** - ENG-150 says suite writes `sha: <sha>` "when it ran"; ENG-151 says "every word requires `sha`". A suite BLOCKER where the scratch checkout failed (suite.md step 1) did not run, so the two disagree on whether BLOCKER carries `sha:`. Proposed fix: decide one rule. Since the manager names the top-of-stack SHA in the launch, the simplest is ENG-150 "`sha: <sha>` on every word (the SHA the manager named)", matching ENG-151. Also align `environment:` (ENG-150: every word; ENG-151: PASS and FAIL only): state "PASS and FAIL; BLOCKER when known". `mechanical` (correct ENG-150 Scope 2 suite line to match ENG-151 Scope 2a).

3. **Item 16 (untested hotspot, acceptance-test word precedence)** - "any spec-gap failure makes SPEC_GAP, all impl-defect makes IMPL_DEFECT" is decided in prompt text. A wrong word sends a task to rework instead of re-spec or the reverse, and no listed ENG-151 case fails when the agent picks the wrong word while writing the section its (wrong) word needs. The hotspot criterion does not list this. Proposed fix: add an ENG-151 cross-field rule that makes the word checkable from the report: `IMPL_DEFECT` has no `## Spec gaps` section, and `SPEC_GAP` is the word whenever one exists (a report with a Spec gaps section and word IMPL_DEFECT exits 3), with a failing fixture; then name that case in the ENG-150 hotspot criterion. The same split for tech-lead `NEEDS_SPEC` (hotspots only) vs `NEEDS_HUMAN_REVIEW` should be checked the same way (NEEDS_HUMAN_REVIEW with a Spec gaps section only when blockers also exist is allowed by the ticket text; state which).

4. **Item 11 / 4 (gap-tag site missed)** - `agents/spec-gate.md` Report back (lines ~127-132 at base) tells the agent to "Mark gaps only the owner can close as `owner`", "Mark a gap `mechanical` ..." and "A `mechanical` gap states the exact fix". Scope 4's "known set" omits it; Scope 2 covers the spec-gate Report section only loosely ("marks become the tags"). With the search criterion "each statement that tells a reader to mark ... names the tag form", this site must be listed. Proposed fix: add `agents/spec-gate.md` Report back (the three statements above) to Scope 4's sites. The other sites match the base: `agents/ticket.md` line 217, `commands/manage.md` lines 619, 846, 877. `mechanical` (add a site to a list in Scope).

## Checks that passed

- Item 1: renamed-word sites match the base search (review.md lines 3, 90, 190, 210; tech-lead.md 29, 62, 78, 85, 109; manage.md 405, 680, 1103); `docs/`, `README.md` hold none. `Status for the manager` exists only in `agents/implementer.md:159` and `agents/docs.md:66`; manage.md Rules line 1755-1756 and common.md line 270 are the stale statements, all in Scope. The missing-report rule has one statement (manage.md Rules).
- Item 2: no test depends on report text (previous gate; unchanged). The "existing tests unaffected" claim stands.
- Item 3: no open questions; decisions (g)-(j) are reflected (Depends on ENG-151, `criterion: <n>:` / `new:`).
- Item 5: words and keys otherwise match design Contracts and ENG-151 (review `tip` every word, acceptance-test `tip` on PASS/IMPL_DEFECT, implementer/docs `reason`, ticket keys).
- Item 9: On merge line replaces an existing CONTEXT.md line; format valid.
- Item 10: `high` is right.
- Item 14: no overlap with ENG-151..156.
- Item 16: every other listed hotspot (review text-only, Required-fixes/Spec-gaps presence, suite groups vs fail, malformed `pr:`, missing `reason:`) has a named ENG-151 failing fixture, and the criterion has the implementer confirm the cases exist first.
- Item 17: the `pr:`/`fail:` repeat exception is stated once (common.md); the unparsed rule is scoped to eight agents and states one rule for the manager.
- Items 12, 15: not applicable.

## Notes

- Gap 1 and 2 may be resolved together by one ENG-151 re-spec plus a one-line ENG-150 edit.
- The ticket's guard (needs_spec when Scope and the `verdict.py` header disagree) is a fine backstop but should not be the first discovery of a known conflict.
