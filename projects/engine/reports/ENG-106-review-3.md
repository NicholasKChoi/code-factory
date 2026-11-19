# ENG-106 review 3

Branch eng-106-spec-gate-standard, tip 082564a, base main. Verdict: **APPROVE**.

## Blocking findings
none

## Acceptance criteria
- No statement says spec-gate runs only on `high` or that `standard` skips it: pass. I grepped commands, agents, pipelines, references, templates, README.md and docs. The remaining hits are the Untested-hotspots item (item 16, stays `high`) and the lean "Gates on a low row" bullet, which is still true.
- Gate order row, Spec check paragraph, Risk and model choice sentence, and Lean section agree: pass. The first three say spec-gate on `standard` and `high` and lint on `low` (manage.md:597, 605, 777). Lean runs only `low` rows through the lint check and keeps `standard` and `high` as `draft`, which is consistent.
- spec-gate.md `description` and ticket.md Lint section agree with manage.md, and item 16 stays `high`: pass (spec-gate.md:3, ticket.md:208-211; the diff does not touch item 16).
- CHANGELOG Unreleased says spec-gate runs on `standard` and `high` and that it reverses the `high`-only rule: pass. The older entry was rewritten rather than left beside it, so nothing contradicts.
- Chore: pass. The diff touches only 4 prose files (CHANGELOG.md, agents/spec-gate.md, agents/ticket.md, commands/manage.md). No script, test, or `ticket-lint.py` change. The implementer reports 469 acceptance and 83 bot tests passing; I did not rerun them.
- No INVARIANTS.md regressions: pass. "Rules agree across agents" holds; all touched files state the same tiers.

## Bot, lint
`commands.lint` and the bot were not run. The diff is prose only and the implementer's record shows no lint-relevant change. No reviewBot findings to reconcile.

## Non-blocking notes
- The Spec check paragraph (manage.md:605-608) now describes only the `low` lint-only pass. It does not say a `standard` or `high` ticket's own lint run (ticket.md Lint) still precedes spec-gate. That is unchanged behavior, so no finding.
- `scripts/next.sh:191` keys on report counters, not risk. I confirmed this from the grep context and it needs no change.

## Coverage
I reviewed the full diff plus greps across commands/, agents/, pipelines/, references/, templates/, README.md and docs/. The UI inspection did not apply (no UI).
