# ENG-072 ticket (re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-072-needs-spec-routing-latest-reports.md
Read at origin/main 43376d6. ticket-lint: clean (exit 0).

## Summary

ENG-072, "Decide a needs_spec row's route from its latest reports, and keep pending gate gaps in an owner-answer re-spec". Bug, component scripts, Risk high, about 60 business-logic lines, no dependencies. I folded in all four spec-gate-1 gaps.

- **Gap 1, the recency signal.** Decided: one counter per id, shared by every report kind. A new report takes n one above the highest n of any `<id>-<kind>-<n>.md`, so "newer" means "higher n".
  - Rejected: mtime (it ties after a clone or pull, and back-to-back test writes can tie), commit order in the state branch (fresh reports are uncommitted), and an order marker in the file (every report format would change).
  - Report names, the dir layout, and the one-argument `next.sh` pick are unchanged, so no migration is needed. A legacy row with misordered numbers corrects itself at its next report.
  - The ENG-068 high-risk rule says a decision kept in prose must move into code. So the numbering and the fold decision move into two new `next.sh` subcommands, each with tests:
    - `next.sh <dir> report <id> <agent>` prints the next report path.
    - `next.sh <dir> gaps <id>` prints the latest spec-gate report path when no ticket report is newer, and nothing otherwise.
  - The order rule is written once in the script and shared by `report`, `gaps`, and the pick.
  - Docs that must change: `commands/manage.md` (the Files report-path paragraph and the verbatim "If that path exists, use the next free n." line, Owner answers, Re-spec route, the Mode next parenthetical), `references/common.md` Reports ("n the next free number" and "take the next free n"), and the `scripts/next.sh` header and `regate` comment.
  - Tests set the order only by the n in file names, never by write timing.
- **Gap 2, the existing tests.** The three existing needs_spec cases keep their assertions; their fixture names may be renumbered. The `reports` helper writes names only.
- **Gap 3, unfolded gaps.** The rule is the gate's: a report's Gaps are unfolded exactly when no ticket report is newer. It is stated once in Owner answers, which calls `gaps`, and the Re-spec route points to Owner answers.
- **Gap 4, criterion 1.** Split into a `run`-forced criterion and a regression-sequence criterion. The regression sequence is two re-specs, then a gate, which must pick `continue`; then one more re-spec, which must pick `run` forced. It fails at the base.
- **High-risk test mapping.** A Context table names the test that fails for each Review-focus-class decision:
  - `report` counting: per kind, as strings, or from an id sharing a prefix (`ENG-1` and `ENG-10`).
  - The pick rule.
  - `gaps` recency.
  - Pick and `gaps` agreeing.
  - The one prose-only item is the Owner answers call. It takes the prose-only criterion: a scenario, plus the base and changed prose quoted in the implementer's report.
- Unverified assumptions is now `none`. Invariants adds "Plugin paths stay portable". Changed criteria are tagged (respec 1), and Re-spec 1 is appended.

## Diagrams

- A flowchart, because the change crosses components: the manager, `next.sh`, agents, and the reports dir.
- An updated state diagram of the needs_spec row.

## Open questions

none

## Overlap

- **ENG-073** (in_progress) adds the `next.sh` allow rule with any arguments, which covers the new subcommands. There is no hard dependency: `next.sh` stays exempt in `test_allow_coverage.py` until then. Until ENG-073 merges, a headless pass that calls `report` is denied, as the existing pick call is today. Both tickets touch `CHANGELOG.md` and different `commands/manage.md` sections.
- **Wider effect:** every launch prompt now takes its report path from `next.sh ... report`. Other kinds' n values jump (for example `-review-7` after `-ticket-6`); no reader depends on per-kind numbering.
- **This report's own name:** it is `ticket-2` as the manager asked, the old per-kind numbering. Its n is still above spec-gate-1, so the pick reads the row as re-specced and awaiting spec-gate, which is correct.

No scratch checkout was made.
