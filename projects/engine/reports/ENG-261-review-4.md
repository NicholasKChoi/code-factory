# ENG-261 review 4

Branch eng-261-planner-hub-file-rule-inventory, tip 2e1ee13d803d5503621b362dcd73ea77582cdcd1, base origin/main. Full review (first review of this ticket). Diff: `agents/planner.md` +11 lines, one new bullet at the end of Plan.

## Blocking findings

None.

## Acceptance criteria

1. pass - `agents/planner.md:62-72` states, for the hub-file case, the numbered `## Rule inventory` written before outlining (after `## Criteria coverage`), fewer larger outlines bounded by one section family up to ~800 lines with rule ids listed, and the rule-id to test mapping with `review-read` for untestable rules. Each appears once, inside Plan.
2. pass - the diff is additions only (11 lines, 0 removed), all inside Plan, and the bullet opens "any other milestone skips them". The sizing line (35-37), the plan template (74-95), and Report back are untouched.
3. pass - the implementer's search is recorded. I repeated it more widely ("200 to 400", "800", "Criteria coverage", "Design questions", "Rule inventory", "plans/", "hub file", "section family"): `agents/implementer.md:58` (implementer's own target), `agents/ticket.md:85-88` and `agents/spec-gate.md:80-81` (~800 for "one unit a split would tear (one state machine, one contract)", with the LOC estimate saying why; these are examples, so a section-family ticket fits them), `scripts/ticket-lint.py:360` (hard error above 800, matches the ceiling), `pipelines/milestone.md:154` (stage step, no plan section list). No contradicting statement.
4. pass - I ran `commands.lint` in the review scratch, which includes `test_allow_coverage.py` (19 OK) and `test_load_budget.py` (4 OK) plus `migration-check.sh`; the diff touches no test file.
5. pass - see Invariants.

Chore check: no pre-existing test assertion changed (no test file in the diff). The change alters planner output only for a hub-file milestone, as the ticket's Scope specifies; spec-gate accepted the Chore type.

Mutation record: `mutation-items.sh check` over origin/main with ENG-261-implementer-3.md printed nothing (the diff adds no test item).

## Invariants

- Rules agree across agents: holds (criterion 3 search; no other prompt states plan sections or a planner sizing rule the bullet contradicts).
- Merging stays gated: holds; no gh call or gate step added.
- Plugin paths stay portable: holds; the only path is `commands/manage.md` as an example of a code-repo file, not a plugin file reference.
- State upgrades are never skipped: not touched (no REPO.md field, state format, or layout change; the plan file is free-form and no script parses its sections - `grep plans/` finds no reader).

## Spec checklist

Contracts: no Key surface named. Scope: nothing out of scope (ticket.md, spec-gate.md, scripts, manage.md untouched). No invented constant (~800 is the existing ceiling). Naming: fine. Engine invariants: as above.

## Bot reconciliation

REPO.md has no `reviewBot` block; section skipped.

## Lint

`commands.lint` passed (bash -n, py_compile, the two unittest stages, migration-check). No issues.

## Non-blocking notes

- `agents/planner.md:62` - "hub file" is also the name of the REPO.md `hubFiles` list (files many tickets edit, no dependsOn). A planner could read the condition as applying only to a file listed there; the ticket means any one file a milestone mostly refactors. Saying "one file" (or "one large file, such as a `hubFiles` entry") would remove the ambiguity. Not blocking: the ticket's own criterion uses "hub file".
- `agents/planner.md:70-72` - the mapping lives in each outline, but the Outlines table has no column for it (only `notes`), and nothing tells the ticket agent to carry the mapping into the ticket or review to read it; the "ticket author and review check the mapping" outcome relies on the outline text reaching the ticket author. The ticket keeps ticket.md and spec-gate.md out of scope, so this is a follow-up, not a defect here.

## Coverage

Reviewed: `agents/planner.md` (whole file), and for consistency `agents/ticket.md`, `agents/spec-gate.md`, `agents/implementer.md`, `pipelines/milestone.md` stages 2-3, `scripts/ticket-lint.py` loc rule, `docs/guide.md`/`README.md` planner mentions. REPO.md Review checklist: Every diff and Engine prompts applied (the new step is run by the planner, reads the hub file in its existing Explore scratch at `origin/<baseBranch>`, writes only into its plan file; nothing headless-unsafe). No UI; preview empty, no inspection. LSP not used (prose only). Nothing I could not review.

## Verdict
verdict: APPROVE
tip: 2e1ee13d803d5503621b362dcd73ea77582cdcd1
