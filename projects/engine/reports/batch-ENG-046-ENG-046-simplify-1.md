# Simplify, batch ENG-046 (single task)

Result: trimmed. New tip 80726c9b7049a87a1248101b9bea941f607c5164 on eng-046-replay-guard-message-when-origin-did-not-move (was ddaf367). Nothing pushed.

Changes (no behavior change):
- scripts/checkout.sh: removed the guard_replay comment that restated the code (the usage header already states the behavior).
- CHANGELOG.md: fixed a dangling "A" line wrap in the Unreleased entry.
- commands/manage.md: wrapped three over-long inserted lines to the file's width.

Checks: bash -n and shellcheck -S warning clean on checkout.sh; unit (bot/tests) 71 OK (18 skipped). Acceptance tests not run (simplify runs unit only).
No style-source or LESSONS rule was undone. Tests left as is; each can fail on the new message.
