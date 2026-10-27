# <Project title>: Spec-review checklist

The spec-review gate holds every diff to this list in addition to INVARIANTS.md. Group by area; each
item is something a reviewer can confirm or refute from the diff.

## Contracts

- [ ] Field, API, and metric names match the Key surfaces section of CONTEXT.md exactly.

## Scope

- [ ] Nothing listed under Out of scope in CONTEXT.md is implemented.
- [ ] No open question from CONTEXT.md is answered with an invented constant.

## Naming

- [ ] Names state intent, not the one mode that is true today. No dead or aspirational enum values.
