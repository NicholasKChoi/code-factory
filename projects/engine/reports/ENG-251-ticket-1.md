# ENG-251 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-251-rebase-caller-action-lines.md`

Summary: "rebase.sh --caller prints the next action and records pushed heads". Type Feature, Milestone M6, component scripts, Risk high (order of operations, force-push script, checkpoint writes). About 120 lines of shell/heredoc logic. Depends on ENG-246 (`state.graph`, `state.update_checkpoint`). Branch `eng-251-rebase-caller-action-lines`. The ticket covers:
- `--caller` parsing and the usage error for a bad value;
- the design's `action:` table, with the line last on every exit path (cleanup line, signal);
- head writes per pushed child through a `python3` heredoc, with no-row, no-PR, and unreadable-state handling;
- byte-identical behavior without `--caller`;
- the `commands/manage.md` Rebases rewrite (a table keyed by `action:`; the reconcile Cases list is left for outline F);
- the doc sites to fix;
- the test rows to add to `tests/acceptance/test_rebase.py`.

Criteria cover M6.3 and M6.5.

Diagram: read, act, record flowchart (an exit-path change).

Open questions: none.

Invariants named: Merging stays gated, Plugin paths stay portable, Rules agree across agents.

Lint: no errors after fixing the Invariants field. Warnings left standing:
- Two review-only/code-search warnings on the manage.md and docs criteria, which are prose.
- `sibling-overlap` with ENG-247, ENG-248, and ENG-249. They share `commands/manage.md`, a `hubFiles` entry, and they edit different sections: ENG-247 owns Batch gate steps 2 to 4, ENG-248 owns the Load-state sections, ENG-249 owns Drive/next/Checkouts, and this ticket owns Rebases. They can run in parallel.
- The same warning for `agents/rebase.md`, `docs/guide.md`, and the two test files, where each ticket makes a different edit. ENG-247 may touch the `agents/rebase.md` opening paragraph; the conflict is textual and the rebase agent can resolve it.
- `state.py` is not at origin/main (new in ENG-246), which the ticket says.

Overlap: none that requires merging tickets. Outline F (reconcile Cases list) is left out of scope and depends on this ticket.

Decision the ticket makes that the design does not state: a `--caller` value outside the six prints no `action:` line (exit 2, empty stdout). A usage error after the caller parsed prints `action: needs-you`.

Scratch checkouts: none made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-251-rebase-caller-action-lines.md
risk: high
questions: 0
