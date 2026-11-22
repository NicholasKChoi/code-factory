# ENG-141 implementer report 7

- Ticket ENG-141, branch eng-141-merge-denial-handoff, tip a833c8a0fef4acd03f1f60d86324648e83ca4b2f
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-141-merge-denial-handoff

## Files touched
- commands/manage.md: new "Plugin script calls" section (call-shape rule, denied-call rule); `$L`/`$G` shorthand removed to literal `bash "${CLAUDE_PLUGIN_ROOT}/scripts/..."` forms; Load state split into separate locate.sh and state-version.sh calls; all six denied-call sites point to the denied-call rule; ticket-lint call split from code-repo.sh.
- commands/upgrade.md: locate.sh block split; permissions check counts only the current-path rule.
- commands/init.md: argument used as FACTORY_DIR without locate.sh; otherwise locate.sh alone.
- commands/drive.md, commands/file.md: locate.sh called alone.
- agents/spec-gate.md, agents/ticket.md: code-repo.sh call, then ticket-lint.py with literal `--spec` path.
- agents/babysitter.md: commit and push.sh as separate calls, push.sh given the scratch checkout path.
- pipelines/discovery.md, pipelines/debug.md: `$D`/`$G` shorthand removed.
- CHANGELOG.md: Unreleased entry.

## Tests
Prose only, no new tests. `commands.unit` (`python3 -m unittest discover -s bot/tests`): 114 run, OK, 37 skipped (discord.py absent locally). Lint (`commands.lint`) not run; no scripts changed. No codegen or build set. No pre-existing tests edited. No acceptance spec added, so no mutation checks apply.

## Doc claims
Each new sentence describes the prose it sits beside. The re-search grep for `$L`, `$G`, `$D`, `L=`/`G=`/`D=`, `$(bash`, `=$(` and `$(...scripts/` in commands/agents/pipelines/references finds only the ban's own example in manage.md. No absolute plugin path added.

## Unverified assumptions
None added beyond the ticket's list.

## Out-of-scope findings
- agents/retro.md:49 and commands/manage.md:842 still call `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py` and similar calls without quoting the path; allowed by the rule (quoted or not), so left as is.
- `$B` (board.py) shorthand left per the ticket.

## Status
needs_review
