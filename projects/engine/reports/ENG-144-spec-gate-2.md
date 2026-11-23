# ENG-144 spec-gate report 2

**Verdict**: NEEDS_SPEC

ticket-lint --spec ran clean (no errors or warnings). Checked at origin/main.

## Gaps

1. **Scope vs Acceptance criteria (risk coverage of the new listing step) - mechanical.**
   Scope says the pre-lint search-and-list applies to "a `standard` or `high` ticket (all risks, both modes)" and that
   the `low` self-check "stays as is". Criterion 1 says "for every risk in both modes". "Standard or high" and "all risks" contradict, and
   it is unclear whether a `low` ticket must also list its sites in Scope. An implementer would guess.
   Fix: state one rule. Either every risk (then `low` also lists the sites for items 2, 11, 17 and Scope drops the "standard or high" wording),
   or `standard`/`high` only (then criterion 1 drops "every risk"). Keep the `low` item 1-15/17 self-check text as the baseline.

2. **Scope, `agents/ticket.md` Re-spec (missing site for the sonnet path) - mechanical.**
   `commands/manage.md` is to tell the ticket agent to "apply each listed fix without re-exploring beyond the
   pattern search", but `agents/ticket.md` Re-spec step 2 today says "Re-explore the code the findings point at, and find why the ticket
   was wrong...". Scope lists no edit to that step and no criterion covers it, so the ticket agent receives contradictory instructions.
   Fix: add to Scope a `agents/ticket.md` Re-spec edit (when every finding passed is marked `mechanical`, apply each stated fix and
   the pattern search without the step 2 re-exploration), plus a criterion naming that case.

3. **Scope, `commands/manage.md` Owner answers (case left undefined) - mechanical.**
   The Owner answers text re-specs "on `sonnet`" for an answer alone and "on `opus`" for answer plus Gaps. The new rule covers a gap list but not
   an answer plus an all-`mechanical` gap list, nor a gap list that mixes spec-gate gaps with tech-lead or rework findings.
   The Risk and model choice row also keeps "a gate's own wording fixes" as `sonnet`, which overlaps the new rule.
   Fix: state in Scope that the sonnet condition is "every finding in the launch is a decided answer or a `mechanical` gap",
   anything else `opus`, and that the table row's "gate's own wording fixes" clause is replaced by the new rule.

## Notes

- Items 1, 3 to 10, 12 to 16 hold. Risk `standard` is acceptable (prompt text only; no `criticalPaths` file touched). `commands/manage.md` line 905
  (lean mode defers an `opus` re-spec) needs no change.
- `agents/spec-gate.md` defines no `designer` mark for gaps; the "none `owner`, `designer`, or unmarked" wording is harmless but the
  `designer` mark only exists on Open questions (ticket agent). Optionally say "unmarked or marked `owner`".
- `agents/spec-gate.md` frontmatter `description` and `docs/guide.md` do not state the gap format; no edit expected there.
- No `next.sh gaps` change is needed (it prints a report path only and does not parse marks).
