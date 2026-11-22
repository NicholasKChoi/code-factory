# ENG-131 ticket report (re-spec 1)

Verdict: re-specced. File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-131-pass-context-check.md`

## Summary

ENG-131 "Add pass-context.sh and the manager's context-cap checkpoints" (Feature, M3, component scripts, risk high). About 135 business-logic lines, up from 120. Depends on none. Covers M3.1 (the cap check and the manager's clean end).

This re-spec folds in spec-gate report 2's untested-hotspot gap using Option A. `pass-context.sh` now takes `check <unit>`. The unit names are a fixed table in the script, and its header says where each one runs:
- a Mode `run` launch group;
- a Batch gate's first launch;
- a milestone stage launch;
- a ticket-stage group;
- a discovery scanner group;
- a debugger launch;
- a babysitter launch in Mode `babysit`.

Any other name, including names for the rejected points, exits 2. That happens before the env or the stream is read, so a check at an unsafe point can never return 3 or write the marker.

New criteria:
- **Unit table**: every listed unit gives `over` and exit 3 on an over-cap stream. An unlisted or rejected name gives exit 2, no `over` line, and an unchanged marker. The rejected alternative is a script that accepts any name.
- **Prompt calls**: a new test reuses the `test_allow_coverage.py` collector to run every `pass-context.sh` call in `commands/`, `agents/`, `pipelines/` and `references/` as written, with the env unset. Each call must print `off` and exit 0. This means manage.md writes one literal call per unit, with no placeholder. The test checks the calls against the script, not prompt wording.

The exit-3 action is now just the tested exit code. Review still reads each call's placement as a backstop; the criterion no longer depends on review alone.

## Changes besides the gap

- **Rebases checkpoint dropped.** At origin/main (after ENG-123), every Rebases call handles the result of a tech-lead update push, a babysitter FIXED, or an Auto-merge exit 0. A check there would end the pass after a push or merge, before the open PRs above it are rebased. The design's own "never" row rules that out. This replaces the design's "rebase launch" checkpoint and design question 1's answer.
- **Debug unit narrowed.** It covers only the debugger launch. The ticket launch after CONFIRMED is routing of the debugger's result, so it gets no check.
- **Overlap list updated.** ENG-123 is removed because it is integrated. ENG-128 and ENG-129 now show as `needs_review`.

## Diagrams

One Mermaid flowchart grouped into read, act and record. It is updated for `check <unit>` and the exit-2 path for an unknown unit.

## Open questions

None in the ticket.

**Designer follow-up, not blocking:** the `<unit>` argument and the unit table extend design/M3.md C3 (`pass-context.sh check`). The where row and design question 1 still name a rebase checkpoint. The designer should bring C3 and the "manager cap checkpoint" where row in line with the ticket. I did not file this as an Open question, so it does not hold the ticket. The spec-gate report and the manager chose this direction.

## Overlap

- **ENG-133 (`draft`, depends on ENG-131):** its stub runs `bash <PLUGIN_ROOT>/scripts/pass-context.sh check` with no unit. With this ticket that call exits 2 and prints no `off`, so ENG-133 needs a re-spec. Its stub call must pass one of ENG-131's unit names, and its criteria and diagram need the same change.
- **ENG-128 (`needs_review`):** manage.md Handoffs and Question board, `docs/guide.md`, CHANGELOG.
- **ENG-129 (`needs_review`) and ENG-130 (`needs_spec`):** CHANGELOG only.

These are rebase-only overlaps (whichever merges first), except ENG-133, which needs the re-spec above.

## Lint

`ticket-lint.py --graph ... --spec <code repo> origin/main` exits 0 with no errors or warnings. The first run flagged two new-file names on the prompt-call test line; I fixed them by marking that line new. No criterion names a search or a mutation command. The script does not exist at the base, so there was no mutation to run.
