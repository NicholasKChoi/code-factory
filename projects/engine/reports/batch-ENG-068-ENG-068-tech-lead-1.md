# Tech-lead: batch ENG-068-ENG-068

## Decision

APPROVE. I opened 1 draft PR. There were no blockers and no untested hotspots.

## PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/118, base `main`, **new**, head pushed `151759f3690004987187aa517d25079ec75cc7a9` (branch `eng-068-spec-gate-untested-hotspot-bar`, draft)

  ## Merge risk
  **low** - prompt prose only: a revert fully undoes it, and it touches no public surface and no `criticalPaths` symbol

  ## Review focus
  No hotspots: this is a prose-only change to two agent prompts. A wording defect makes spec-gate stricter or looser for `high` risk tickets before they are built. Tech-lead's unchanged untested-hotspot check still catches anything spec-gate misses, and a revert undoes the change.

- Issue line: `Fixes #114`. ENG-068 is the only ticket whose Source names `GitHub issue #114`.
- Stack footer: `#118` only, a standalone PR on `main`.

## What I reviewed

- Commit range `43376d6..151759f` (`origin/main`..branch): 2 commits (d52915f, 151759f).
- Files: `agents/spec-gate.md` (+11), `agents/ticket.md` (+7/-1), `CHANGELOG.md` (+6). Total +24/-1, all prose.
- Stack check: the branch diff against `origin/main` contains only this task. ENG-067, its dependency, is integrated (PR 117), and `origin/main` is the merge base.
- Invariant "Rules agree across agents": I grepped agents/, commands/, pipelines/, references/, docs/, README.md and templates/ for the by-eye and untested-hotspot rule. Spec-gate item 16, the ticket.md Write bullet, and tech-lead.md Untested hotspots all use the same test bar and the same Review focus set. manage.md already routes spec-gate NEEDS_SPEC to a re-spec. Nothing refers to spec-gate items by number. I found no contradiction.
- No item touches irreversibility, security, concurrency, a contract break, or an open question (PROJECT.md has none).

## Non-blocking notes

- Item 16 makes a `high` risk ticket for this repo, where much of the logic is prompt prose, need a script plus a test for each hotspot decision. This is intended, since tech-lead already applies the same bar, but expect more script-backed Scope on high-risk engine tickets.
