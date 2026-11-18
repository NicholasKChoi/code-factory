# ENG-080 spec gate (report 4)

**Verdict: NEEDS_SPEC**

Gaps 1-4 of report 2 are closed (Invariants set, agents/discovery.md in Scope, case list, compared text). Two new gaps remain.

## Gaps

1. **Docs / agreement (restatement missed) - agents/discovery.md "Issues" bullet of the standalone scanner (line 63 at origin/main).** It states a second discovery cover test: "Every one that no BACKLOG.md bullet, ticket, or open board item covers is an item ... an issue is filed work, so it is never 'already filed'". Scope's grep terms ("already cover", "covers it", the out-of-scope append) do not match it ("covers is an item"), and the opening-paragraph edit does not touch it. The ticket's own criterion 4 (every statement agrees) would then fail on it, and an implementer would leave it stale or guess. Fix: add this bullet to Scope, widen the grep to `cover` (covers, covered), and say what the bullet becomes (see gap 2).

2. **Correct as written - issues have no file, so the new rule files every open issue again.** The standalone scanner reports open GitHub issues as findings; their evidence is an issue number, not a file and symbol. Under the case "finding names no file: no match, filed", an issue already carried by a BACKLOG.md bullet (Source: GitHub issue #N), an open ticket, or an open board item would be filed again. Today's prose test, comparing the item to the bullet, avoids that. The watermark only limits re-scans, not an issue still above the watermark or one cut by `maxItems`. The ticket must say how an issue-sourced finding is matched. owner? no, a spec decision. Fix: add a case: a finding whose evidence is an issue number matches an item that names the same issue number (bullet Source, ticket Source, board item), regardless of file; state it in Backlog intake and have the Issues bullet point to it. Same for findings with no file in other scanners (a CI failure, a dependency alert, a milestone idea): say that they match by the same run URL, alert id, or issue number when the item cites it, or else state that these are always filed; do not leave it as an unintended side effect.

## Notes

- Existing tests: no test under tests/ asserts on intake or discovery cover wording (tests only write BACKLOG.md fixtures). Criterion 6 is fine.
- "Open board item" has no definition for the case with `questionBoard` false; one clause saying board items are read only when a board exists would help.
- Criterion 3's search is over prose wording only, which is allowed.
- Risk `low`, LOC 30, On merge `none`, no migration: fine. No other open ticket in TASK-GRAPH.md touches Backlog intake.
