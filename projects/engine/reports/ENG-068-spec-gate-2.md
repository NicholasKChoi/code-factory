# ENG-068 spec-gate report 2

**Verdict: READY**

## Gap closure

1. Waiver (owner gap): closed. Scope 1 and criterion 3 now drop the waiver; the only proposed fix is to move the decision into code with a test on that code. This matches `agents/tech-lead.md` Untested hotspots ("Do not drop the entry"), which stays untouched.
2. Set definition: closed. Scope 1 and 2 define the set as every entry tech-lead would write under Review focus, citing `agents/tech-lead.md` "Merge risk and review focus" (line ~193-216 at origin/main). The three classes are examples only. Criteria 2 and 5 agree.

## New checks (none open)

- Files and sections exist at origin/main: `agents/spec-gate.md` Check (15 items, last is Unverified assumptions), `agents/ticket.md` Write bullet at line 128, `agents/tech-lead.md` sections.
- Ordering with ENG-067 is stated (Depends on, re-read at the ENG-067 tip). ENG-067 edits Explore first, a different section, so no throwaway overlap. Criterion 6 protects its edits.
- Criteria are reviewable. The base spec-gate item 2 accepts "a test or reviewer can confirm", so the manage.md scenario would pass at base and fail under the new prose, as criterion 2 claims.
- Docs: grep of docs/, README.md, pipelines/, commands/ for "by eye" and "untested hotspot" finds only `commands/manage.md:1102` (describes tech-lead's NEEDS_SPEC handling, still true). No doc enumerates the gate's checks.
- Tests: no test depends on this prose.
- Risk `standard` is right: agent prompts are not in `criticalPaths`, and no strongModelTrigger applies.
- Open questions none. On merge `none`. Unverified assumptions `none` is right for prose-only. Invariants names "Rules agree across agents", which fits.

## Notes

- Criterion 7 (implementer's report quotes base prose) is checkable only from the report; fine.
- Tech-lead caps Review focus at three entries, and a `high` PR always has at least one. The spec-gate item lists entries "tech-lead would write", so it inherits the cap; no change needed.
