# ENG-004 ticket 2 (re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-004-checkout-sh-scratch-and-clean.md
Lint: `ticket-lint.py` prints nothing (clean).

## Summary

ENG-004 "Add scratch and clean to checkout.sh" (scripts, Feature, M1, Risk now high, ~200 business-logic
lines, depends on ENG-003) re-specced against the revised design/M1.md and spec-gate 1. Scope now follows
the design's tmp name `.tmp-<slug>@<leaf>-XXXXXX` and owner rule (slug = text between `.tmp-` and the first
`@`; no `@` means never touched), the `@`-free slug check, every `scratch` existing-path row (own scratch and
checkout-free plain dir replaced; plain dir holding checkouts exit 2 `holds checkouts`; task checkout,
untagged clone, other project's scratch, file or symlink exit 2; legacy exit 5; all before any change),
the unbounded checkout walk, path-to-branch, tag validity, `kept (no checkout tag)` and the closed reason
list (including `remove failed`), parent cleanup, the ordered clean steps, and skipping rows with an empty
`branch` cell. Tests hand-build the second project. Criteria changed or added are tagged `(respec 1)`;
covers M1.4 (`scratch`) and the M1.2 scratch/clean rows of `test_checkout.py`, including the design's
coverage row (slugs `eng`/`eng-x`, `@` slug exit 2, three-segment branch judged by `clean`).

Gate items folded in: gap 1 (tmp naming, via design), gap 2 (Risk high), gap 3 (plain dir holding
checkouts), gap 4 (untagged clones); notes on the reason list, depth/path-to-branch, empty branch cells,
and hand-built second project.

## Diagrams

Kept the cross-component scratch data-flow flowchart; rewrote the `clean` read/act/record flowchart for
the three ordered steps, tmp owner rule, untagged row, and parent cleanup.

## Open questions

none

## Overlap / manager action

- ENG-003 (`needs_spec`) still reads against the old design: tmp name `.tmp-<slug>-<leaf>-XXXXXX`; its
  checkout test treats any `code-factory.checkout` value as a checkout (design now: only `task`, or
  `scratch` with a project); its `remove` makes every non-checkout path exit 2 `not a checkout`, while the
  design now removes a checkout-free plain dir and refuses only one that holds checkouts (`holds
  checkouts`) or an untagged clone. ENG-004 assumes ENG-003's end state per the revised design (slug check,
  `@` tmp name, checkout walk, tag read, parent cleanup as shared helpers); its Scope says to factor any of
  these that ENG-003 leaves inline. ENG-003's re-spec should provide them so ENG-004 does not.
- Could not check ENG-003 helpers against code: ENG-003 has no branch.
