# ENG-137 implementer 11 (Rework 1, text)

- Ticket: ENG-137. Branch: eng-137-drive-pass-babysit-ci-wait-foreground. Tip: 3c9bee44d670fa613489529779a713d864ee8034. Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-137-drive-pass-babysit-ci-wait-foreground. Not pushed.
- Files touched: `commands/manage.md` (3 lines). The ticket's Rework 1 checkbox is ticked.
- Changes (the exact replacement text from review-10, applied verbatim):
  - Batch gate: "(in a drive pass, in the foreground, ...)" became "(in a pass run with `CODE_FACTORY_DRIVE_PASS=1`, in the foreground, ...)".
  - Mode `babysit` background wait: "Outside a drive pass, wait ..." became "Outside a pass run with `CODE_FACTORY_DRIVE_PASS=1` (an interactive or single-session `drive`, or a `drive once` typed in an interactive session), wait ...".
  - Mode `babysit` other exits: "Anything else (in a drive pass, any exit but 0 and 124):" became "Anything else (in a pass run with `CODE_FACTORY_DRIVE_PASS=1`, any exit but 0 and 124):".
- Doc claims: the three sentences above. They are true of the surrounding Mode `babysit` text, which keys the foreground wait on the variable at `:1516`.
- Tests: none (prose only). Mutation checks: not applicable. Codegen, build, lint, and unit were not rerun, since the change is three prose lines in a markdown file.
- The unkeyed "In a drive pass" in the CHANGELOG entry is left as is. Review-10 called that note non-blocking.
- Status: needs_review.
