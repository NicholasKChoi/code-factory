# ENG-150 spec gate, report 2

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-150-gate-agents-write-verdict-block.md`
Read at `origin/main` (after fetch). `ticket-lint.py --graph ... --spec` exited 0 with no errors or warnings. No scratch checkout was made.

## Verdict: NEEDS_SPEC

## Gaps

1. **Item 16 (untested hotspots, high risk)** - the ticket's own "Untested hotspots" criterion says the only machine decision lives in `verdict.py` (ENG-151) and that this ticket adds no runnable decision, and that review "checks the search against the implementer's list". Tech-lead would write these Review-focus entries, and none has a test that fails when its logic breaks (a reviewer reading is not a test):
   - acceptance-test word precedence: any spec-gap failure makes `SPEC_GAP`, all impl-defect makes `IMPL_DEFECT` (a wrong word sends a task to rework instead of re-spec, or the reverse);
   - review `text-only: yes|no`: a wrong `yes` makes the manager skip acceptance-test and run review in delta mode for a rework that was not text-only (a gate skipped, which a revert does not bring back);
   - suite: `### <task id>` Required-fixes groups present only for stale-test and impl-defect tasks, matching the `fail:` lines (a wrong group copies another task's fixes into a Rework);
   - tech-lead `pr:` lines: `<head sha>` and `new|update` per pushed PR, which manage.md records as `headSha` and uses to start babysit and rebases (a wrong head follows a push that a revert does not undo);
   - the missing-`reason:` and missing-`## Spec gaps` / `## Required fixes` cases: a word that requires a section or key but the report omits it.
   ENG-151's parser checks only the grammar (word set, one block, repeatable keys, section shape). It does not check these cross-field rules, so no test pins them.
   Proposed fix: move the cross-field rules into code the prompts call, with tests on that code. For example, `verdict.py <agent> <report>` also fails (exit 3) when: `REQUEST_CHANGES` or `IMPL_DEFECT` has no Required-fixes item or `REQUEST_CHANGES` lacks `text-only:`; `NEEDS_SPEC` / `SPEC_GAP` has no Spec-gaps item; a suite `fail:` line classed stale-test or impl-defect has no `### <task id>` group (and no group exists for another class); a `pr:` line is not `<task id> <number> <head sha> new|update`; a non-`needs_review` implementer/docs word lacks `reason:`. Each agent's Report back then says to run it and fix the report before returning, and this ticket names the ENG-151 tests that fail on each break. That needs ENG-151's contract changed and ENG-150 to depend on ENG-151, which departs from the plan's dependsOn, so the owner chooses. `owner`

2. **Item 5 / 13 (Rules statement scope)** - Scope 5 turns manage.md Rules "whose summary has no verdict" into "a report with no valid verdict block". That Rules sentence covers every agent that returns a report (simplify, rebase, babysitter, debugger, ...), and only eight agents write the block. Read as written, a simplify report would be unparsed and rerun every time. Proposed fix: the Scope line and criterion say the no-valid-block case applies only to the eight agents that write the block; every other agent keeps the missing-output rule only. `mechanical` (correcting criterion and Scope wording; site: `commands/manage.md` Rules, the sentence at the "An agent that returns without its output" bullet; common.md Reports must say the same).

3. **Item 2 / 13 (tech-lead facts the block cannot carry)** - Scope 2 says a pushed new branch with no PR yet has no `pr:` line, and a failed `pr.sh create` or non-fast-forward stop can leave branches pushed without a PR. manage.md Batch gate step 4 "Record origin's tip" runs `checkout.sh task` for each task tech-lead pushed, and Stale PR body needs each update's rewritten / failed / saved-file / `next.sh`-exit state. None of that is in `pr:` lines (task, number, head, new|update). The ticket does not say where the manager reads them, so an implementer must guess (read prose above the block, or add a key the design does not have). The non-fast-forward scenario criterion checks only the `pr:` line. Proposed fix: state that tech-lead keeps listing every pushed branch with its SHA and each update's body state in the report text above the block, that manage.md reads those from that text and only the recorded heads and the word from the block, and add a criterion for the new-branch-pushed, no-PR case.

4. **Item 2 (Rework in place step 1 coverage)** - Scope 5 makes the Required-fixes checklist "the report's `## Required fixes` items, copied verbatim". Rework `<gate>` also takes tech-lead (via owner answer), babysit, owner, rebase, and a suite FAIL that has only spec-gap or environmental tasks, none of which write `## Required fixes`. The ticket does not say how those checklists are built (as today), nor whether the suite's `### <task id>` heading line is copied under `### Required fixes` or only the items. graph.sh only needs an unticked `- [ ]` item, so either works, but an implementer must pick. Proposed fix: a criterion that the copy applies to review, acceptance-test, and suite reports, that other gates build the checklist as today, and what happens to the group heading (copy the items only, or the heading too).

5. **Item 2 (vague criterion)** - the last search criterion forbids "a spec-gate gap mark in the untagged form". An implementer grepping `mechanical` or `owner` also hits babysitter ("Strictly mechanical"), planner, and ticket.md "open questions (marked `owner` or `designer`)", which are not spec-gate gap marks. Proposed fix: state it as "each statement that tells a reader to mark or read a spec-gate gap as `owner` / `mechanical` names the bracketed tag form `[owner]` / `[mechanical]`; the four sites in Scope 4 are the known set, and the open-question marks `owner` / `designer` are unchanged". `mechanical` (criterion wording; site: the criterion under Acceptance criteria).

## Checks that passed

- Item 1: every named file and section exists at `origin/main`; the rename sites match the search (`agents/review.md` lines for description, Contract, Bar, Verdicts; `agents/tech-lead.md` Load step 3, non-blocking-note paragraph, Blockers found, step 3 stop; `commands/manage.md` Run log example, Gate order table, Human-stop). `docs/`, `README.md`, `scripts/`, `tests/`, `bot/`, `templates/` hold no `REQUEST CHANGES` or `NEEDS HUMAN REVIEW`.
- Gap-tag sites match: `agents/ticket.md` Re-spec step 2, `commands/manage.md` Owner answers, Re-spec route, Risk and model choice ticket row.
- Item 2 tests: no unit, acceptance, or bot test reads an agent's verdict words or report text (`next.sh gaps` returns only a path). The "existing tests are unaffected" claim holds.
- Item 5: words, keys, and tags match design/M4.md Contracts "Verdict block" and "Required fixes and Spec gaps".
- Item 8: no open question; PROJECT.md Decisions are empty.
- Item 9: the CONTEXT.md line the On merge replaces exists (line 34). Format is valid.
- Item 10: `high` is right (guarded invariant behavior, cross-component contract).
- Item 11: stale statements found and all in Scope: `commands/manage.md` line 197 (short summary), `references/common.md` Reports ("short summary"), `agents/implementer.md` and `agents/docs.md` "Status for the manager". `docs/guide.md` and `README.md` state no report format.
- Item 14: no overlap with ENG-151..156; ENG-155 edits other manage.md parts and depends on ENG-154, which depends on this ticket.
- Item 17: the `pr:` / `fail:` repeat exception is stated once, in common.md, so no other statement of that rule exists.
- Items 12, 15: not applicable.

## Notes

- Item 2: the existing review report format "Spec gaps (NEEDS_SPEC)" and tech-lead's NEEDS_SPEC line format (`task - file:lines - how it could break - test case to add`) become `## Spec gaps` lines; the implementer should keep those fields.
- If gap 1 is taken, LESSONS.md's script-call rule applies (stdout lines, exit codes, `allow.sh` rule group) to the new prompt call.
