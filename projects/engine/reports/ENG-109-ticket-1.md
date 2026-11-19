# ENG-109 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-109-control-fit-exit4-cap.md

Bug, scripts, low risk, about 20 LOC, no dependencies, Milestone none, Priority low. Invariants: Merging stays gated, listed because lint matches scripts/**; no gh call is added.

Cause: in `scripts/control.py`, `waiting` prints the project path up to twice in a tail that `fit` never cuts. For a long path, `fit` has no text left to cut. With empty text it still appends `…`, so the reply exceeds `CAP`. The earlier "never cut the commands" rule is what makes this unfixable by cutting.

Fix: keep the full commands whenever they fit. When they cannot fit, use a short tail with no project path. The switch is decided in one place. `fit` no longer adds `…` to empty text. Criteria:
- a regression test on a long nested path, for `drive` and for `file` with `driveOnAnswer`, with and without QUESTIONS.md;
- the fallback still writes the request and still says how to start the drive;
- the switch boundary is tested on both sides;
- existing short-path tests are unchanged.

Diagrams: none. Open questions: none. Overlap: none. `main`'s request path (control.py:71) is untouched, as instructed.

The wording and the exact boundary are left to the implementer. Lint: exit 0. This is a `low` ticket, so spec-gate items 1 to 15 were not run separately beyond the lint.
