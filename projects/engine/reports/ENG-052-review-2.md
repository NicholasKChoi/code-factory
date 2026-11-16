# ENG-052 review 2 (delta, text-only rework)

Verdict: APPROVE

Delta 086a44d..6f4eccf touches only commands/manage.md, one line (the end of the paragraph at ~line 65). The added sentence matches the Required fix from review 1 verbatim: "Every other mode that takes the lock does the closing board check (Question board) before its final summary, then `$L release $PROJECT_DIR` as the mode's last command." The run/drive/babysit order pointer and the release-last-before-return fact are kept. Nothing else changed.

Blocking findings: none.
Non-blocking: unchanged from review 1 (line-wrap note; handoff filing placement, a BACKLOG candidate).
Coverage: delta diff only; no tests (prose-only Bug).
