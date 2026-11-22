# ENG-130 ticket author (report 3, re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-130-board-questions-link-code-permalinks.md

## Summary

ENG-130 "Link repo code in research board items as GitHub permalinks", Chore, component agents, standalone, Risk standard, about 18 prose lines (`agents/research.md` Board item section plus a CHANGELOG entry), no dependencies. Re-spec 1 folds in spec-gate report 2:

- Gap (SHA source): Scope now says how the link is built. In the code repo (the path `scripts/code-repo.sh` prints), fetch origin, take the SHA from `git rev-parse origin/<baseBranch>`, and confirm the line with `git show <sha>:<path>`. A permalink is built only for a line seen at that ref. Every other citation stays plain `path:line`: a working-tree read, a source line not checked at that ref (the `frame` depth case), another branch tip, or a state-dir file. Criterion 1 is retagged `(respec 1)` to match.
- Note (length): a new Scope bullet and a `(respec 1)` criterion cap links per item to the one or two lines that decide the question, and the rule says why (the board text length cap in `templates/QUESTIONS.md`).
- Note (trace): the trace criterion `(respec 1)` now asks for two recorded traces: a confirmed line gives a correct permalink, and a frame-depth or working-tree line gives plain `path:line`.
- Discord link previews are added to Out of scope (a `bot/` concern).

Criteria cover: the permalink rule and fallbacks, the report Sources scope and the pointer-only rule, the citation cap, the two-case trace, unchanged `templates/QUESTIONS.md`, `bot/`, and `scripts/`, the CHANGELOG entry, and invariants.

## Diagrams

None. One component, outside the core control loop.

## Open questions

none

## Overlap

None found.

## Lint

The ticket is `standard` risk, so I did not run the spec-gate self-check; spec-gate runs on it. `ticket-lint.py --graph --spec origin/main` printed no errors or warnings (exit 0).
