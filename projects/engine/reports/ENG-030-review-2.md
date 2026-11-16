# ENG-030 review 2 (delta)

Branch eng-030-drive-triage-every-pass, tip 07547054071d3412ec6f3c1e1c43eea6b1213bf2, delta from 4276c17.

**Verdict: REQUEST CHANGES** (one text finding: CHANGELOG)

## Findings 1-4 from review 1
All four landed verbatim; the delta touches only those lines (init.md, manage.md x2 hunks, milestone.md).
1. manage.md Intake lead sentence: matches. Pass.
2. manage.md count-line paragraph: matches. Pass.
3. milestone.md 1b sentence: matches. Pass.
4. init.md sentence: matches. Pass. Note: the line is now long (not rewrapped); cosmetic only.

Nothing new introduced. No other references to the old count-line format remain (grep).

## Blocking finding
1. `CHANGELOG.md:5-8` - contract (text) - The Unreleased entry is stale. It says intake runs "in every pass that holds the manager lock", which the final rule contradicts: `babysit` and a named `debug` or `retro` hold the lock and do no intake. It also shows the old `triage: found <n> untagged, ...` form without the per-pass fields. Direction: replace the first bullet with:

```
- Backlog intake now runs once in every `run`, `discover`, and `next`-picked pass, and in a named
  `milestone <id>` that starts a milestone (`run` after reconcile, `discover` at its step 4, other picks
  and a drive's terminal picks right after the lock), over every untagged item, so a `milestone`,
  `debug`, or `discover` drive pass no longer leaves them. Each such pass that keeps a run log logs a
  `triage: found <n> untagged, tagged <t>, filed <f>, asked <a>, left <l>` line, plus one `triage:` line
  per item tagged or filed.
```
Facts kept: intake runs once per pass at the stated points; covers every untagged item; drive passes no longer leave them; a per-pass count line plus one line per item tagged or filed.

## Notes
- The no-board interactive two-waits spec question remains a known non-blocking note.
- Review 1 non-blocking notes 2 and 3 unchanged.

## Coverage
Reviewed `git diff 4276c17..HEAD` and the CHANGELOG diff against origin/main. Lint, unit, and UI inspection not rerun (prose-only delta; text changes only).
