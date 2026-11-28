# ENG-164 implementer report

Branch eng-164-scratch-subdir-per-agent, tip 34fcdb8cf0c34b60d5e1f247caca9a749c588f82, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-164-scratch-subdir-per-agent

Files:
- references/common.md: scratch bullet now requires an agent-and-id subdirectory, mkdir -p, no root or relative path, fallback to a checkout dir when no scratchpad is set.
- agents/suite.md: step 4 logs to `<scratchpad>/suite-<batch>/unit.log`; fallback dir under $TMPDIR or /tmp.
- agents/research.md: high-effort row uses a `research-<id>` subdirectory.
- CHANGELOG.md: Unreleased entry.

agents/review.md "scratch dir" means the scratch checkout; left alone. No scripts or tests changed; no mutation checks or Bug regression apply (prose only, Chore).

Tests: `python3 -m unittest discover -s tests/acceptance` hit the 500 s timeout with no output, so it did not complete. It is not a result. The change touches no code.
Build, lint, codegen: not run (prose only).
Invariants: rule stated consistently in the three files; no PR step and no absolute plugin path added.
Doc claims: common.md scratch bullet and suite.md step 4 as written above; true by the edited text itself.
Unverified assumptions added: none. Out-of-scope findings: none.

Status: needs_review
