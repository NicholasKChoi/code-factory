# ENG-149 review 12 (delta b06a433..807c354)

Verdict: APPROVE

Delta mode, text-only rework. I checked that each Required fix landed verbatim and that the change touches nothing else.

## Required fixes
All seven landed verbatim. The `git diff` touches only these seven lines in five files.
1. scripts/question-bot.sh:294: the skip echo matches. `bash -n` passes. No test asserts the old or new wording (grep of tests/).
2. commands/drive.md:44-45: matches. The text reflows across a line break, which is harmless.
3. commands/file.md:49-50: matches.
4. commands/manage.md:557-558: matches.
5. docs/guide.md:414: matches.
6. docs/guide.md:363: "every manager mode but `status`, `drive`, and `file` run" matches.
7. docs/guide.md:367: "the next start without `--only` serves every registered board" matches.

Facts that survived: the skip line still names the served board and `$b`. A plain start or stop ends the `--only` run. The skip counts as success. Nothing else changed.

## Findings
- Blocking: none.
- Non-blocking: the replaced lines in drive.md, file.md, manage.md and guide.md run past the surrounding wrap width. This is cosmetic, and the replacement text was dictated.

## Acceptance criteria and invariants
This was a delta review of prose and one echo string. Behavior is unchanged, so the verdicts from earlier reviews stand. No invariant paths are touched.

## Coverage
I reviewed only the b06a433..807c354 diff in the task checkout. I ran no tests and did no UI inspection.
