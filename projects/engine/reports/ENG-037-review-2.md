# ENG-037 review 2

Verdict: APPROVE. Delta mode, tip 8f353d7 against 9f1c83d (text-only rework).

Required fixes, each checked:
1. agents/review.md Bug bullet: the "criterion names a concrete input scenario and the behavior the corrected prose must produce for it, and the record is instead that scenario..." text landed verbatim. The other facts survive: Context says prose only, base prose quoted with file and base SHA, changed prose quoted, `test` finding for a missing record or already-right base prose, runnable code still needs the failing test.
2. agents/implementer.md: the "review files a `test` finding for a missing record or base prose that already gives the right behavior" statement was added at both places (the process paragraph and the report list). Existing facts are intact: scenario, base prose with file and SHA, changed prose, `git show <base>:<path>`, no `regress-<id>` checkout, `needs_spec`.
3. templates/ticket.md: one blank line removed.

Criterion 1 (four-place statement with a, b, c): PASS. ticket.md and agents/ticket.md were already fine; review.md now has (b); implementer.md now has the `test`-finding statement. The delta touches only these three files, nothing else.

Non-blocking: the implementer.md:81-83 sentence "A Bug with any runnable code..." runs long on one line. Cosmetic only.

Scratch checkout removal follows this report.
