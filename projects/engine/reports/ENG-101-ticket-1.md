# ENG-101 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-101-control-py-status.md

Title: control.py status. Component scripts, Feature, M2, Risk standard, depends on ENG-100, ~170 LOC.
Adds the `status` subcommand to `scripts/control.py` (new in ENG-100), per design Status format
(option A): Manager, Tasks, Ready, Board, Last drive, trim to 1900, `unavailable` lines. Criterion M2.2.
Planner answers adopted: Q2 (cap line outcome is `at the N-pass cap`), Q3 (no effect on status; it
stays in ENG-100), Q5 (test runs `lock.sh status` once before before-hashes). Q1 also applied: status
prints `Manager: unavailable` and exits 0.

Diagrams: one flowchart (reads only, no control loop change).
Open questions: none.
Overlap: ENG-100's test_control.py may pin `status` as exit 2; Scope says to edit those tests.
Lint: ticket-lint with --spec exits 0 (after marking control.py and test_control.py as new in ENG-100).

Spec checks 1-15 (standard ticket): 1 ok (new files marked), 2 ok, 3 ok, 4 ok (Merging stays gated),
5 ok (names from design and ENG-100 Scope), 6 ok, 7 ok, 8 ok, 9 n/a (On merge none), 10 ok,
11 ok (no doc untrue; header usage comment fixed), 12 n/a (CLI takes no structured input),
13 ok, 14 ok, 15 ok (drive-log forms listed).

Judgment calls to check:
- Added a last-resort hard cut to 1900 chars with `…` (design only gives item and ready trimming; a long
  Manager phase could otherwise exceed the cap).
- A Board source failure prints `Board: unavailable (...)` with no item lines; Tasks and Ready both go
  `unavailable` together (shared source).
- Read ENG-100 from its ticket Scope only (no branch yet); ENG-100's holder-summary function name is
  not fixed by its ticket, so ENG-101 refers to it by role.
- No scratch checkout was made.
