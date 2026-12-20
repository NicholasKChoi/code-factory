# ENG-252 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-252-merge-qualify-open-automerge-py.md

Summary: "Add merge.sh qualify and merge.sh open (scripts/automerge.py) to decide Auto-merge qualification". Type Feature (M6 launch type left as Feature, since it adds new CLI behavior), component scripts, Milestone M6, Risk high (Merging stays gated; the decision gates merges; ordering of classes and pin; over 250 LOC), LOC ~280, Depends on ENG-246 (read from its ticket Scope for `state.graph`, `deps`, `checkpoint`, `recorded_head`, `StateError`). Scope: new `scripts/automerge.py`, `merge.sh` dispatch, header, and usage, the `qualify` evaluation order and each class's source, pin rules, repeat rule via `declines`, `open` per the Final summary rule, manage.md Auto-merge section only, and `tests/acceptance/test_automerge.py`. Criteria cover M6.3 and M6.5: one case per class, both precedence orders of adjacent classes, each pin source, merge-risk unreadable, stale-body check behavior, checks exits, repeat rule, `maxMergeRisk` empty exit 4, `open` with `resolved:` and `integrated`, existing `merge.sh` subcommands unchanged, manage.md byte shrink of at least 5,000 B.

Diagram: one flowchart (crosses components: merge.sh, REPO.md, gh, stale-body.sh, graph, logs).

Decisions I made that the design leaves open (all in Scope; no owner question):
- `qualify` evaluates classes lazily in Decline-line order, so `stale-body.sh check` (which logs and may PATCH) runs only when `risk` and `gate` hold.
- `stale-body.sh check` exit 3 is class `stale-body`; any other failure of it is class `gate` (the design's Behavior rules row).
- `stack` (DQ4 default): graph rows with the PR; their dependency rows that have a `pr` and are not `integrated` fail it; a dependency with no PR, with no row, or sharing the PR's own `pr` cell is ignored.
- The head passed to the repeat rule is the recorded head, never the pin, matching `merge.sh decline`.
- `requireChecks` true requires `<exit>:<line>` and false requires `none`, else exit 2; absent `requireChecks` reads as true.
- `<checks>` exit 1 with a `no current head` line is `no-head`; other exit 1, 5, and any other non-zero are `checks-failed`; 124 is `checks-pending`.
- `open` ignores `checkpoint.json` and makes no `gh` call; ordered by PR number.

Lint: `ticket-lint.py --graph ... --spec` leaves no errors. Remaining warnings:
- `automerge.py does not exist at origin/main`: expected, the ticket says it is a new file.
- `sibling-overlap` against ENG-247, ENG-248, ENG-249, ENG-251 on `commands/manage.md`: it is a `hubFiles`-style conflict the plan says is mechanical (each ticket edits a different section; Section ownership table), so no Depends on is added. The warnings on `README.md`, `test_allow_coverage.py`, and `checkpoint.json` come from those tickets' Scope, not edits ENG-252 makes (ENG-252 only names `README.md` generally in a search list and `test_allow_coverage.py` as a check that must pass).

Open questions: none. Overlap with other tickets: none that this ticket's work throws away. Follow-up D2 owns Batch gate step 5, babysit, Open-PR pass, and Final summary prose; this ticket leaves them and keeps the Auto-merge bold labels so their references resolve.

Not run: no scratch checkout made; no mutation criterion needing one; the manage.md section size was not re-measured.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-252-merge-qualify-open-automerge-py.md
risk: high
questions: 0
