# ENG-129 review 8

- Branch eng-129-mutation-record-keyed-by-break, tip 2f62300, base origin/main (ENG-125 already on main). Full review (not delta).
- Verdict: **REQUEST CHANGES** (one text-only finding)

## Blocking findings

1. `CHANGELOG.md:5-7` - contract (text) - The entry says "every test, row, case, or assertion they add or change must match a failing break". Read item by item, that includes every test they *change*. The prose puts only added tests in the checked unit, plus the rows, cases, and assertions that are added or changed (`agents/implementer.md:70-72`, `agents/acceptance-test.md:72-74`, `agents/review.md:92-94`). So a pre-existing test whose only change is setup is outside the unit, but the entry says it needs a break. The entry claims more than the prose does (Bar: a doc sentence the diff adds that says more than the change does).
   Direction: replace the whole entry with this text, verbatim:
   "- The implementer's and acceptance-test's mutation record is now keyed by break (file and symbol broken,
     the test, row, case, or assertion it was run against, the assertion that failed), and every test they
     add, and every row, case, or assertion they add or change, must match a failing break before they
     report. Review checks each such item in the implementer's tests against the implementer's reports and
     files a blocking `test` finding for one with no failing break."
   Facts the replacement must keep: the record is keyed by break; it covers both the implementer and acceptance-test; an entry has three parts (file and symbol broken, what the break was run against, the assertion that failed); every item must match before they report; review checks the implementer's tests against the implementer's reports; a missing break is a blocking `test` finding.

## Spec gaps

None.

## Acceptance criteria

1. (respec 1) Record keyed by break, unmatched item rewritten or deleted, no "unchecked" entry, ENG-124 and ENG-125 text kept: **pass**. `agents/implementer.md:145-153` and `agents/acceptance-test.md:91-98` have one entry per break with what was broken, what it was run against, and the assertion that failed. Every item must match a failing break, an item with no failing break is rewritten or deleted before the report, and the record lists no unmatched item. Neither file mentions "unchecked". "For each stated choice, name the alternative you substituted" and the `mutate-<id>` scratch statement are both still in each agent.
2. (respec 1) The checked unit reads the same in all three agents: **pass**. All five statements (implementer paragraph :70-72 and record :148-149, acceptance-test paragraph :72-74 and record :93-94, review :92-94) name tests added, plus rows, claimed cases, or assertions added or changed in added or pre-existing tests, with untouched pre-existing items outside the unit. Acceptance-test's "passing" qualifier matches the ticket ("its record covers its passing tests, as today").
3. (respec 2) Review's check: **pass**, at `agents/review.md:92-104`. A missing entry, or a break that failed only on a setup error, a timeout, another row, or another assertion, is a blocking `test` finding. On a first review the implementer's tests are every test; on a later review, all but those an earlier acceptance-test report names, and acceptance-test's record stays its own check. The record is every implementer report, and a later edit of the test or of the broken code voids a break. In delta mode the newest report holds the breaks. Review runs no mutation for the check. The delta/acceptance sentence (:43-45) and the Bar item (:189) were reworded and remain true.
4. No agent, command, pipeline, reference, or doc left untrue: **pass**. Grepping `agents commands pipelines references docs` for "mutation" finds, outside the changed files, only `agents/spec-gate.md:90`, `agents/ticket.md:184-193`, and `references/common.md:137,198-233`. None states the record's shape, and none conflicts with the unit (common.md:198 says what a check covers within a test, not which tests are in scope; see note 2).
5. Unit and acceptance suites pass, no test edited, no wording test: **pass**. The diff touches no test file (`git diff --name-only` over `tests` and `bot/tests` is empty). The implementer recorded 114 bot tests OK (37 skipped) and 557 acceptance tests OK. Review did not rerun the suites (review.md: run no acceptance tests).
6. No INVARIANTS.md regressions: **pass** (below).

Chore check: prose only. No pre-existing test assertion changed, and nothing the owner sees changes.

## Invariants touched

- Rules agree across agents: holds. The record shape the implementer writes ("Mutation checks" item) is what review reads. No reader in manage.md or pipelines/ expects the old per-test shape.
- Merging stays gated: holds. No PR create, ready, or merge step was added.
- Plugin paths stay portable: holds. The only paths added are `$PROJECT_DIR/reports/...` state paths, and no plugin file is named.

## Spec checklist

- Key surfaces: no field, API, or metric names changed. Out of scope: nothing implemented. Open questions: none. Naming: fine.
- Engine invariants: every statement of the rule agrees across agents (above). No REPO.md field or state format changed, so no migration is needed. No gh merge path added. No plugin paths.

## Lint

`commands.lint` ran clean (exit 0, no output, so shellcheck ran). The diff contains no scripts.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## REPO.md review checklist

- Every diff: no REPO.md field changed, so no migration is needed. No `${CLAUDE_PLUGIN_ROOT}` paths. The cross-agent rule grep is above. CHANGELOG has an entry (finding 1 is about its accuracy).
- Engine prompts: the new review step reads `$PROJECT_DIR/reports/<id>-implementer-<n>.md` and `<id>-acceptance-test-<n>.md`. Both are written by the agents (common.md Reports), and every review launch passes PROJECT_DIR. Nothing in it needs a dialog or a write outside the repo.
- Scripts, Bot, Hook: not touched.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Non-blocking notes

1. `agents/implementer.md:74` "Break the line the unit exercises" and `agents/acceptance-test.md:76` "Break code the unit's path reaches": the paragraph now says "item", and review.md:92 uses "the unit" for the whole set. "the item" would read consistently. The ending "are not in it" (implementer :71-72, acceptance-test :73-74) has no named antecedent. Both read correctly in context.
2. `references/common.md:198` ("A mutation check covers each table row, each case a test's name claims, and each assertion") does not limit itself to added or changed items. It is not contradicted, and the ticket says it needs no change.

## Coverage

Reviewed the full diff of `CHANGELOG.md`, `agents/implementer.md`, `agents/acceptance-test.md`, and `agents/review.md`, the surrounding paragraphs of each, the grep hits above, and the ticket and implementer report 7. No REVIEW.md exists at the repo root.
