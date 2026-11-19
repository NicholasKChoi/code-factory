# ENG-106 implementer report 2

Ticket ENG-106, branch eng-106-spec-gate-standard, tip 082564a6fcc16a633c2e668c985e32312dfb7848, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-106-spec-gate-standard (base main cfb8965).

## Files touched
- commands/manage.md: Gate order row (`spec-gate (standard, high), lint (low)`), Spec check paragraph (spec-gate on standard and high; lint-only for low), Risk and model choice sentence.
- agents/spec-gate.md: front-matter description now says standard- or high-risk; item 16 untouched (still `high` only).
- agents/ticket.md: Lint section: self-check of items 1 to 15 for `low` only; `standard` or `high` skips it.
- CHANGELOG.md: the existing "Spec-gate runs only on high" Unreleased entry rewritten to state the reversal, so there is one non-contradicting entry.

## Checked, no change needed
- Lean section: "Gates on a low row: the lint spec check" is still true (lean takes low rows only); the standard/high-stays-draft sentence is still true.
- scripts/next.sh re-spec awaiting-gate logic keys on report counters, not risk; no change.
- README.md, docs/guide.md, pipelines/*, references/*, templates/*: grep found no high-only or standard-skips-spec-gate statement (remaining hits are the Untested-hotspots item, which stays high only).

## Tests
- `python3 -m unittest discover -s tests/acceptance`: 469 OK.
- `python3 -m unittest discover -s bot/tests`: 83 OK (21 skipped, discord.py absent).
- Lint: `bash -n` on scripts/migrations and `py_compile` on scripts/*.py pass; shellcheck not run (not installed locally, per REPO.md).
- No new tests, no pre-existing test edited, no mutation checks (prompt prose only; the ticket forbids prose-wording tests). Codegen and build not set.

## Doc claims
- manage.md Gate order: "spec-gate (`standard`, `high`), lint (`low`)"; Spec check: "spec-gate runs on `standard` and `high` tickets. A `low` ticket was checked against spec-gate's list by its own ticket agent". These are prompt statements; no code backs them beyond ticket-lint.py --spec, which is unchanged.
- CHANGELOG: "Item 16 stays `high` only." True per agents/spec-gate.md item 16 heading.

## Invariants
Rules agree across agents: manage.md, spec-gate.md, ticket.md, CHANGELOG now state the same tiers (grep for "only high" patterns clean).

## Unverified assumptions added
none. Out-of-scope findings: the ticket's cited discovery report is absent (noted in the ticket already).

Status: needs_review
