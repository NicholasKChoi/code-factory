# ENG-216 review 9

- Branch: eng-216-ticket-visual-criteria-property-mechanism, tip 36e40d2d7da96410234958f00a6d224a20eb68ef
- Base: origin/main a35f027 (merge-base = origin/main); full review (first review of this ticket).
- Diff: `agents/ticket.md` only, +13/-1 (one commit).

## Blocking findings

none

## Acceptance criteria

1. Prose-only Chore, pre-existing tests keep their assertions, no script changes: **pass**. `git diff --stat origin/main...HEAD` lists only `agents/ticket.md`; `mutation-items.sh` prints only its `at` line (no test items; empty-set hash). The change alters only the ticket agent's instructions, nothing an owner sees.
2. Scenario 1 (banner "not rendered", Scope class only stops animation): **pass**. New Write bullet at `agents/ticket.md:158-164` requires naming the property a test reads (computed style, visibility, bounding box, loaded font faces) and checking the Scope mechanism against the dependency at the pinned version, and states the banner/animation case directly. Base (a35f027) lines 156-157 verified as quoted; `git show origin/main:agents/ticket.md | grep -c "visual state"` = 0. Implementer report quotes base (file, SHA) and changed text.
3. Scenario 2 (assumption says property A, criterion asserts B; rows cannot fit viewport): **pass**. New bullet at `agents/ticket.md:230-233` reads each criterion against Unverified assumptions and Scope's numbers and fixes the contradiction; base "Check criteria you can run" (a35f027 lines 212-225) covers only searches, diffs, quoted code, and mutation criteria, as the report says. Unverified assumptions bullet (`agents/ticket.md:210-211`) adds "Apply what the reading shows to the criteria and Scope".
4. `agents/acceptance-test.md` and `agents/review.md` agree (respec 1): **pass**. `agents/acceptance-test.md:60` ("asserts it as rendered") and `agents/review.md:61` (compares computed styles of states the ticket distinguishes) are consistent with naming the property a test reads; `references/common.md:196-197` likewise. Neither edited, as Scope allows.
5. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Rules agree across agents: holds. Grepped `agents/ commands/ pipelines/ references/` for visual state, computed style, Unverified assumptions; spec-gate item 13/15 (`agents/spec-gate.md:99-116`) do not conflict (spec-gate states no visual-state rule, per ticket). The new Write bullet does not dictate test setup, so it agrees with the "Do not dictate a test's setup" rule in the same file.
- Merging stays gated: holds; no gh calls added.
- Plugin paths stay portable: holds; no paths added.
- State upgrades: not touched (no REPO.md field, template, or state format change).

## Spec checklist

Contracts, Scope (out-of-scope files untouched: spec-gate.md, implementer.md, references/, ticket-lint.py), Naming, Engine invariants items: all hold. No open questions; no invented constants.

## Linter

`commands.lint` run in the scratch: exit 0 (no script changed).

## Review bot

REPO.md has no `reviewBot` block; skipped.

## Conventions

Bullet style, line wrapping, and example-in-parentheses form match the sibling bullets in the same sections (`agents/ticket.md:156-157`, `:225-229`). No ticket ids or factory pointers in the shipped prose.

## UI inspection

Not run: `commands.preview` is empty and the diff changes no UI.

## Non-blocking notes

- The implementer report's Mutation checks says "None" but quotes no `mutation-items.sh` `at` line. The script at the tip prints `at 36e40d2 e3b0c44298fc1c14` (empty item set; no test file differs from the merge-base), so the "None" record is accurate; not raised as stale.
- The new reading check sits under "Check criteria you can run", whose intro speaks of criteria that name a command; the bullet is a read-only check. Placement is what the ticket's Scope dictates; harmless.

## Coverage

Reviewed: `agents/ticket.md` (full diff and surrounding Write / Check criteria sections), base text at a35f027, `agents/acceptance-test.md:60`, `agents/review.md:61`, `agents/spec-gate.md:95-125`, `references/common.md` Tests, `docs/guide.md` and `README.md` (no statement made stale). REPO.md Review checklist: Every diff and Engine prompts sections applied; no new step, reader, or input introduced.

## Verdict
verdict: APPROVE
tip: 36e40d2d7da96410234958f00a6d224a20eb68ef
