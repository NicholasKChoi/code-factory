# ENG-212 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-212-resume-unparsed-report.md

Summary: "Resume an agent whose report has no verdict block instead of rerunning it". Component commands, Chore (no change to what agents decide or the owner sees; the rerun path stays), Risk standard (adjacent invariants: Rules agree across agents, Plugin paths portable, Merging stays gated), about 30 lines of prose. Depends on ENG-211 (it edits `commands/manage.md` too, though a different section). Scope: the manage.md Rules bullet (exit 3 with reason `no ## Verdict heading` from an agent this session launched is continued with SendMessage; other reasons, agents from earlier passes, and a still-unparsed resumed report keep rerun-once); one report-only-fix sentence in each of the eight agents' Report back; the `references/common.md` Reports sentence that says an unparsed report is rerun. All criteria are review-checked prose, since no test can run prompt text. Not changed: `scripts/run-pass.py` and `verdict.py`, because the script driver has no agent to resume; their tests are named as keeping their assertions.

Diagrams: none required.
Open questions: none.
Overlap: `ticket-lint --graph` warns `sibling-overlap` with ENG-210 on `agents/suite.md` and `references/common.md`. The warning stands. ENG-210 edits only the Shell commands scratch bullet in common.md and only reads suite.md. This ticket edits the Reports section and suite's Report back, so the two can run in parallel. The later ticket for #290 edits `agents/implementer.md` and `agents/review.md`; this ticket's edit to those two is one sentence in Report back, so that ticket should depend on this one.

Self-check: not run, because Risk is standard (spec-gate runs it). The searches behind items 2, 11 and 17 ran over `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md` and `tests/` and are listed in Scope.

Judgment calls for the manager: I put the resume rule in common.md as well as the eight agents, so the eight sentences stay short and agree. Resume is limited to the `no ## Verdict heading` reason, as the issue states.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-212-resume-unparsed-report.md
risk: standard
questions: 0
