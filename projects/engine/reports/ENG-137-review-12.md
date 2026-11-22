# ENG-137 review 12 (delta, text-only rework 1)

Tip 3c9bee44d670fa613489529779a713d864ee8034, delta from 5b3b75b8 (review-10). Verdict: **APPROVE**.

Delta: `commands/manage.md` only, 3 lines changed, nothing else touched.

Required fixes from review-10 landed verbatim:
- `:1276` now "(in a pass run with `CODE_FACTORY_DRIVE_PASS=1`, in the foreground, as Mode `babysit` states)".
- `:1508` now "Outside a pass run with `CODE_FACTORY_DRIVE_PASS=1` (an interactive or single-session `drive`, or a `drive once` typed in an interactive session), wait with a background shell command, which notifies you when it exits:". The `ci-wait.sh ... # run_in_background` block follows unchanged.
- `:1541` now "Anything else (in a pass run with `CODE_FACTORY_DRIVE_PASS=1`, any exit but 0 and 124):".

Grep of `commands/manage.md` for "drive pass", "foreground" and "background" next to wait/CI found no remaining unkeyed CI-wait statement:
- Keyed: `:962`, `:1276`, `:1357`, `:1508`, `:1516`, `:1541`.
- Unkeyed mentions are about other things (handoff items `:68`, `:1449`, `:1490`; launch rule `:179`, `:955`; retro, caps), not the CI wait.

Acceptance criteria 4, 9, 10 and 12 (failed in review-10 only on this finding) now pass. All others are unchanged from review-10 and pass.

Non-blocking note carried over: the CHANGELOG's unkeyed "In a drive pass" is disambiguated by its closing sentence, so no change is required.

Coverage: delta diff and the manage.md grep only. No tests are involved, and no lint rerun was needed for a prose-only change.
