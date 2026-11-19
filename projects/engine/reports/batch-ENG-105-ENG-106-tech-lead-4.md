# Tech-lead gate: batch ENG-105-ENG-106

**Decision: OPENED** (no blockers, no untested hotspots)

## PRs (each based on main; not a stack)

1. https://github.com/NicholasKChoi/code-factory/pull/154 - base `main` - new - head 18967e52155aaabb84ef7178ac6d63667cbb29dd (ENG-105, branch eng-105-next-sh-unbulleted-items)

   ## Merge risk
   **low** - a revert fully undoes it, the script's arguments and output lines are unchanged, it touches no `criticalPaths` symbol, and acceptance tests pin each parse case.

   ## Review focus
   No hotspots: the parse is seven lines, and `tests/acceptance/test_next.py` pins every case it decides (tag after other text for `run` and `debug item`, continuation-line and unbulleted tags ignored, lean mode, each bullet counted once, unknown parentheses skipped).

2. https://github.com/NicholasKChoi/code-factory/pull/155 - base `main` - new - head 082564a6fcc16a633c2e668c985e32312dfb7848 (ENG-106, branch eng-106-spec-gate-standard)

   ## Merge risk
   **low** - prompt prose only: a revert fully undoes it, and it touches no public surface (API, schema, CLI, config) and no `criticalPaths` symbol.

   ## Review focus
   No hotspots: prose-only change to which risk tiers get spec-gate; every statement of the rule (Gate order row, Spec check paragraph, Risk and model choice, spec-gate's description, the ticket agent's Lint section) was changed together and agrees.

Both bodies set with `pr.sh body` (`body #154 rewritten`, `body #155 rewritten`); titles set by `pr.sh create`. Issue lines: #154 `Fixes #152`, #155 `Fixes #150` (no other ticket names either issue).

## Reviewed

- Base: origin/main cfb89657518cd1a6eb7036f9aba3af3a87d5c286 (merge-base of both branches).
- ENG-105: cfb8965..18967e5 (3 commits): scripts/next.sh +7/-2, tests/acceptance/test_next.py +41, CHANGELOG.md +2.
- ENG-106: cfb8965..082564a (1 commit): commands/manage.md +3/-3, agents/ticket.md +2/-2, agents/spec-gate.md +1/-1, CHANGELOG.md +5/-3.
- Stack check: each branch's diff against main holds only its own task; no open PR existed for either branch.
- Invariant "Rules agree across agents": grepped commands/, agents/, pipelines/, references/, templates/, README.md, docs/, scripts/ at the ENG-106 tip; no remaining statement that spec-gate is `high`-only or that `standard` skips it. Item 16 stays `high` (implementer.md:97, templates/ticket.md:61). Lean section unaffected (lean runs only `low`). ENG-105 brings next.sh in line with manage.md Backlog intake (tag anywhere in the first line).
- Merging stays gated: neither diff adds a gh pr create/ready/merge path.

## Non-blocking notes

- ENG-105: an untagged bullet whose prose contains a known tag in parentheses (for example `- tidy the guide (docs) later`) now counts as tagged and forces `run`/`debug item`. That matches the documented rule; noted only so the behavior is not a surprise.
- The main checkout (/home/choin/git/code-factory) has uncommitted edits to scripts/next.sh and tests/acceptance/test_next.py; they may conflict with #154 when the owner commits them.
