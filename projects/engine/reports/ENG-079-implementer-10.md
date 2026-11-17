# ENG-079 implementer-10 (Rework 1)

- Branch eng-079-bot-restart-on-change, tip 4b7630ecaf90fc280cac0e6faa5775deab06d749, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-079-bot-restart-on-change.
- Own-commit check skipped: the checkout had no origin/<branch> ref.
- Touched: tests/acceptance/test_question_bot_stale.py only. Now a ScratchCase (with_state = False); plugin root is self.s.code, committed with self.s.git / self.s.commit; the no-git case uses self.s.root/plugin; env is self.s.env plus XDG_DATA_HOME, XDG_CONFIG_HOME, discord env, and login wait. All four cases and assertions unchanged. All three Rework 1 boxes done.
- Tests: the 4 stale cases pass. Full acceptance run 343 OK. Unit (bot/tests) 74 OK, 21 skipped (no discord.py).
- Mutations (all in scripts/question-bot.sh:86, each undone and confirmed by git status):
  - HEAD:bot changed to HEAD: test_change_outside_bot_keeps_running failed ('running' not found).
  - HEAD:bot changed to HEAD:bot_x: test_restarts_after_bot_change failed.
  - `|| true` removed: test_no_git_ancestor_still_starts failed.
  - test_unchanged_head_keeps_running was not mutated.
- Lint: py_compile and shellcheck -S warning clean. Codegen and build are unset.
- Bug regression against base: unchanged from the earlier pass; this rework did not change it.
- Unverified assumptions added: none.
- Out-of-scope findings: none.
- Status: needs_review
