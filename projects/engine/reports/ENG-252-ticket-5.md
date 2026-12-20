# ENG-252 ticket report 5 (Re-spec 2)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-252-merge-qualify-open-automerge-py.md

## Summary

ENG-252, "Add merge.sh qualify and merge.sh open (scripts/automerge.py) to decide Auto-merge qualification". Component scripts, Milestone M6, Risk high, about 300 LOC, Depends on ENG-246. I re-specced it in place to fold in the three gaps from spec-gate report 4. I checked the code at origin/main (2489f11): the `commands/manage.md` Auto-merge Decline line class list, and the `scripts/merge.sh` decline header and code.

- Gap 1 (pin and `no-head` with a non-zero `<checks>` exit). Scope class 5 now says where the pin comes from for each caller, and lists the only cases that give `no-head`:
  - `batch`, `babysit`, and `open-pr` with `requireChecks` false take the recorded head as the pin. With no recorded head the class is `no-head` whatever `<checks>` holds, because `no-head` comes before the checks classes.
  - `open-pr` with checks takes its pin only from an exit-0 `<line>`.
  - Exit 1 with a `no current head` line gives `no-head` for any caller.
  - `open-pr` with checks and any other non-zero exit gives the checks class and never reads the recorded head. This matches the base text, which keeps `no-head` for a failed PR view or exit 1 `no current head`.
  - The Pin criterion adds the rows for `open-pr` with checks and no recorded head: exit 124 gives `checks-pending`, exit 5 gives `checks-failed`.
  - The checks criterion's `not qualified at <sha>` row now holds with a recorded head and without one.
- Gap 2 (class order, mechanical). The criterion now names its adjacent pairs and leaves out `checks-pending`/`checks-failed`. It covers `no-head` against a checks class both ways: for batch/babysit with no recorded head, exit 124 and an exit 1 with another line each give `no-head`; with a recorded head, an exit 1 line naming `no current head` also gives `no-head`.
- Gap 3 (detail-drop, mechanical). There is a new criterion: a detail ending in ` head <hex>` gives the same stdout as `merge.sh decline`. The detail is dropped and the `issue:` line is printed, and when the repeat rule holds the decline line back both calls print only the `issue:` line. A test compares the two calls.
  - I confirmed at the base that the `merge.sh` decline header says the `issue:` line is "printed whether or not the decline line printed".
  - The pattern search over the ticket found the Scope exit-3 sentence and the repeat-rule criterion both saying "prints nothing" when the repeat rule holds the line back. Both are corrected: Scope says "no decline line", and the criterion says "and the detail carries no head".
- Changed criteria are tagged `(respec 2)`, and `## Re-spec 2 - 2026-12-20` is appended. There is no branch work.

Diagrams: the existing component flowchart is unchanged.

Open questions: none.

## Lint

`ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main` printed no errors. The warnings that remain:

- **sibling-overlap with ENG-247 to ENG-255 and ENG-257.** These are on hub files (`commands/manage.md`, `docs/guide.md`, `README.md`, `test_allow_coverage.py`) and on files this ticket only cites or reads (`declines.py`, `checkpoint.json`, `TASK-GRAPH.md`, `test_lock.py`, `babysit-start.sh`, `commands/init.md`, `commands/upgrade.md`). In manage.md this ticket edits only the Auto-merge section and the Stale PR body bullet. Spec-gate 4 accepted these warnings.
  - The `scripts/merge.sh` overlap with ENG-257 may be new since that report. ENG-257 does not edit `merge.sh`: it names the `merge.sh` headers only as the shape for its own header and cites their `run` step 0 references. Its manage.md edits are `run` step 0, Mode merge, and Open-PR pass, which are not sections this ticket edits. So the two can run in parallel.
- **review-only on the two prose criteria** (manage.md citations, and the Stale PR body bullet / guide row). Both cover prompt and doc text that no test can run, and spec-gate accepted them.

## Overlap

There is no new overlap. ENG-256 still owns the prose that calls Auto-merge, and ENG-250 owns Recorded PR head.

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-252-merge-qualify-open-automerge-py.md
risk: high
questions: 0
