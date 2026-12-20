# ENG-247 review 6 (delta, text-only)

Tip reviewed: de4dc6c4747a99701e5ae3c983271e00a81beaaa. The delta is `ff653878e41c7c6a0d32673ecf47b6034b351107..HEAD`.

Rework 1's Required fix: commands/manage.md:1690. The delta is one hunk in that paragraph. The new text is the exact replacement review-4 quoted, only re-wrapped across lines. Each fact survives:
- An update task with no member above it, or only new tasks above it, is trimmed.
- Each `skip` member is not trimmed but is still rebased onto a moved member below it.
- An update task's trim is a commit on its tip, so tech-lead's plain push is a fast-forward.

The change touches nothing else.

No blocking findings. Acceptance criteria, invariants, and the lint and bot checks are unchanged from the earlier approved scope. This delta was not re-run in full.

## Verdict
verdict: APPROVE
tip: de4dc6c4747a99701e5ae3c983271e00a81beaaa
