# ENG-030 implementer 2 (Rework 1)

Branch eng-030-drive-triage-every-pass, tip 07547054071d3412ec6f3c1e1c43eea6b1213bf2, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-030-drive-triage-every-pass.

Files touched:
- commands/manage.md: Intake lead sentence (review finding 1) and run-log count-line paragraph (finding 2), verbatim.
- pipelines/milestone.md: stage 1b sentence (finding 3), verbatim.
- commands/init.md: one line (finding 4), verbatim.

Tests: lint exit 0; unit 71 tests OK (18 skipped). No new tests (prose only).
Doc claims: the four review replacement texts, copied verbatim (line wraps only).
Mutation checks, pinned outputs, bug regression: not applicable (prose).
Codegen/build: none set.
Invariants: Rules agree across agents now holds for the lead sentence and init.md.
Unverified assumptions added: none.

Out-of-scope findings: CHANGELOG.md `## Unreleased` entry still says "every pass that holds the manager lock" (review non-blocking note 1 gives replacement wording); not in the Required-fixes checklist, so left unchanged. Also unresolved: review Spec gap on no-board interactive intake vs one owner wait (for the manager).

Status: needs_review
