# ENG-203 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-203-lint-sibling-overlap-path-matching.md

Summary: Bug, component scripts, standalone, Risk standard, about 40 LOC, Depends on none. Cause: `sibling_overlap` in `scripts/ticket-lint.py` intersects the exact strings `scope_paths` returns, and `scope_paths` accepts any `x.word` token (`sys.path`, `0.3`, `board.parse`). It also never equates `allow.sh` with `scripts/allow.sh` or `./x` with `x`. The fix is confined to `sibling_overlap`, so the `--spec`, `criticalPaths`, and invariants checks that also read `scope_paths` are unchanged. Nine criteria: each defect has a regression test that fails at the base, plus the guards (a bare real file name still warns, different directories do not pair, placeholders and globs are dropped, one warning per distinct file, existing tests keep their assertions).

Diagrams: none (single component).

Open question (owner): whether to exempt hub files (`CHANGELOG.md` is in most Scopes, `README.md` and `docs/guide.md` in many) from the warning. That needs a source for the list, likely the `hubFiles` list ENG-199 adds. It does not block this ticket.

Overlaps: lint warns `sibling-overlap` with ENG-200 on `scripts/ticket-lint.py`, and I left it standing. ENG-200 edits `main` and the exit-2 paragraph of the header docstring. ENG-203 edits `sibling_overlap` and the `sibling-overlap` paragraph, so the sections differ. ENG-199 imports `scope_paths` unchanged. ENG-201 changes only `run-pass.py`. The first draft of this ticket named directories and `allow.sh` in Scope and itself showed the noise, so I reworded them.

Lint: `ticket-lint.py --graph --spec` reports no errors. Warnings left: the ENG-200 sibling-overlap above, review-only (the header-docstring criterion, which is text), and open-question.

Scratch checkout: none created.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-203-lint-sibling-overlap-path-matching.md
risk: standard
questions: 1
