# ENG-229: Warn on a criterion that asserts how code is organized

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 30 (one `re.search` and `rep` call in `spec_checks`, the header entry in `scripts/ticket-lint.py`, one bullet extension in `agents/ticket.md`; tests excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #309; discovery report `discovery/standalone-2026-12-09-1.md` item 2

## Context

`ticket-lint.py --spec` warns `review-only` only when a criterion says a reviewer reads the code. Two criteria in another repo's tickets (a helper "is shared with" another function; a component "imports no server-only module") passed lint and bounced at spec-gate, because they state how code is organized and no test input can tell the two structures apart. The warning is a lint warning on the writer's side; the exit code and every existing rule are unchanged, so no behavior the owner sees changes.

## Scope

- `scripts/ticket-lint.py`, `spec_checks`, in the Acceptance criteria loop next to `review-only`: add warning rule `structure-claim`, reported per criterion line, only under `--spec` like its neighbours. It matches phrasings that assert code structure: a helper or logic "shared with/between" something, "not shared", "shares the <noun> with/of", "imports no", "does not import", "never imports", "through a (private|shared) helper". The issue's regex is a starting point; the implementer adjusts it so the false-positive case below does not warn. The message says the criterion states how code is organized, which no test input can tell apart, to keep the structure in Scope, and to state what a test observes (outputs that agree on a table of inputs; a module that loads with a forbidden import made to throw).
- `scripts/ticket-lint.py` module docstring: add a `structure-claim` entry beside `review-only` (rule, trigger, and that it is a warning needing `--spec`). That docstring is the only doc of the rules; the user guide and spec-gate name `ticket-lint.py` but no rule list, so neither is untrue after the change.
- `agents/ticket.md`, Write, the "Criteria describe behavior, not today's code" bullet: extend it so a criterion never asserts how code is organized (a helper is shared, a module imports or avoids another); that goes in Scope, and the criterion states what a test observes because of it. `agents/spec-gate.md` already rejects such criteria, so it needs no edit.
- `tests/acceptance/test_ticket_lint_spec.py`: add cases in the style of `test_review_only_criteria_warn_per_phrasing` and its neighbours. Existing tests keep their assertions; the search found none that pins the full set of warning rules or a criterion the new rule matches.
- Existing open tickets under `tickets/` are not edited. A search of their criteria found at least one (`ENG-194`, "a sibling that shares a file with the linted ticket") that the issue's regex matches; it is the false-positive case the implementer must exclude.

**Out of scope:** checking Scope lines (the rule reads criteria only); detecting every structure assertion; changing `review-only`, the exit code, or any other rule; edits to `agents/spec-gate.md`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] With `--spec`, a criterion saying a helper or logic is shared with/not shared with another function (for example "a test fails if the folding is not shared with `normalizeName`") produces one `structure-claim` warning at that criterion's line; exit code stays 0. The base prints no such warning.
- [ ] With `--spec`, a criterion saying a module imports no / does not import / never imports another module (for example "The component imports no server-only module; the type check and lint pass") produces one `structure-claim` warning at its line. A test covers each phrasing family in Scope as a table (shared with, not shared, shares the X with, imports no, does not import, never imports, through a helper).
- [ ] A criterion that describes observable behavior (outputs of two functions agree on a table of inputs; a module loads while a forbidden import throws) produces no `structure-claim` warning, and neither does a criterion where "shares a file with" describes data (a sibling ticket that shares a file with the linted ticket). A test fails if the rule matches that last phrasing.
- [ ] Without `--spec`, `structure-claim` never prints, and a clean ticket still prints nothing. A test fails if the rule runs without `--spec`.
- [ ] The warning text states that the criterion describes how code is organized and tells the writer to keep the structure in Scope and state what a test observes; a test pins the stated advice, not the full sentence.
- [ ] The `scripts/ticket-lint.py` docstring lists `structure-claim` with its trigger, and `agents/ticket.md` carries the added rule in the "Criteria describe behavior" bullet (review-checked: text no test can run).
- [ ] Pre-existing tests keep their assertions; `commands.lint` and `commands.acceptance` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none
