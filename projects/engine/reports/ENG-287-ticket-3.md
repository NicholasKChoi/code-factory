# ENG-287 ticket report (3), Re-spec 1

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-287-port-run-command.md`

Both spec-gate gaps were `[mechanical]`, so I applied each stated fix and skipped re-exploration.

- Scope 3, allow script bullet: replaced with a statement that `scripts/allow.py`'s header already names `run-command.py` and needs no edit. Because ENG-267 is integrated, the shell form of the allow script is gone at the base.
- Criterion 62 (tagged `(respec 1)`): the search scope drops `tests/` and now covers `scripts/` header comments and messages only. Tests that keep old-path `run.sh` rows are covered by Scope 3's rule and the `Scratch.run("scripts/run.sh", ...)` criterion.
- Pattern search: no other criterion or Scope line names `tests/` as a doc-search scope, and no other line names `allow.sh`.
- Appended `## Re-spec 1 - 2026-12-22`. No branch work exists.

Lint (`ticket-lint.py --graph --spec`):
- The remaining errors are "path does not exist" for new files (`run-command.py`, `locate.py`). `locate.py` comes from ENG-286, which is not integrated yet.
- The `sibling-overlap` warnings come from later draft M7 port tickets. They edit different lines of shared prompt files and READMEs, and each depends on the same ENG-264/266/268 base. They are not throwaway work.
- The `review-only` and `code-search` warnings on criterion 62 stand. The criterion covers doc and header wording, and `test_allow_coverage.py` runs the call lines.

Diagrams: none. Open questions: 0.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-287-port-run-command.md
risk: standard
questions: 0
