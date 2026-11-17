# ENG-077 implementer report 1

Ticket ENG-077, branch eng-077-next-report-agent-name, tip baacdb3, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-077-next-report-agent-name`. Resumed the earlier commit; verified it against the ticket, no changes needed.

Files: `scripts/next.sh` (report agent must match `^[a-z][a-z-]*$`, exit 2, stderr names agent; header updated), `tests/acceptance/test_next.py` (two tests), `CHANGELOG.md` (Unreleased entry).

Tests: test_next 23 OK; full acceptance 339 OK. Rejection test covers Review, review2, -review, 2fa, re_view, "re view"; acceptance test for `spec-gate` after ticket-1 prints `ENG-1-spec-gate-2.md`. Existing tests unchanged.

Mutation: replaced the regex in `scripts/next.sh` with `^.*$`; rejection test failed `0 != 2` for each bad name; reverted (git checkout).

Callers: grep of agents/commands/references/pipelines finds only `commands/manage.md` (lines 158, 163, 380, 1079); agent names are placeholders, `research`, `simplify`: all counted form.

Doc claim: header comment in next.sh says report rejects an agent that is not "a lowercase letter then lowercase letters and `-`", matching the regex at the check.

Lint: bash -n, shellcheck -S warning, py_compile clean. No codegen/build. Working tree clean.

Unverified assumptions added: none. Out-of-scope findings: none.

Status: needs_review
