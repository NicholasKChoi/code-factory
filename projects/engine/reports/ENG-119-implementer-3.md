# ENG-119 implementer report 3

Ticket ENG-119, branch eng-119-respec-route-docs-item-pointer, tip a98162b3efa1d8623d7b05b6de4aab5bfd37f52d,
checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-119-respec-route-docs-item-pointer.

## Files
- commands/manage.md: Re-spec route gets a sentence before the spec check/lint step.
- pipelines/docs.md: Intake line said the standalone ticket stage files the proposal; now points at standalone.md `## ticket` and says it covers a re-spec.
- CHANGELOG.md: Unreleased entry.

## Doc claims
- manage.md Re-spec route: "For a Bug ticket, each time the ticket agent returns a re-spec report, whether it was continued with SendMessage or relaunched, file each `## Proposed docs item` in it as `pipelines/standalone.md` `## ticket` says; a lint format-fix resend that returns the same report files nothing again." True per standalone.md lines 27-30 (re-spec covered; match rule in Backlog intake prevents duplicates).
- docs.md: "filed per `pipelines/standalone.md` `## ticket`, which also covers a re-spec" true per standalone.md:27.

## Prose-only Bug scenario
Scenario: Bug re-spec report carries `## Proposed docs item`. Base (main, `git show HEAD~1:commands/manage.md`): Re-spec route has no mention of "Proposed docs" (grep count 0), so no filing instruction. Changed: sentence above instructs filing.

## Tests / checks
No tests added (prose only). `python3 -m unittest discover -s bot/tests`: 114 run, OK, 37 skipped (no discord.py). Lint command parts: bash -n on scripts/migrations and py_compile passed; shellcheck not re-run (no shell changes). No codegen/build configured. No mutation checks (no code).
Doc check: grep of manage.md and pipelines found only docs.md as differing; debug.md already points at standalone.md.

## Invariants
Rules agree across agents: Re-spec route, standalone.md, agents/ticket.md agree; bullet format not restated.

## Out-of-scope findings
None. Unverified assumptions added: none.

Status: needs_review
