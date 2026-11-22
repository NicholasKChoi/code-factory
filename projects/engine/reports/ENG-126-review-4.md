# ENG-126 review 4

- Branch eng-126-ticket-existing-tests-set-members, tip f0237e70da7c9401548bf2cfab82f068287ec0b0, base origin/main
- Mode: full review (first review of this ticket)
- Verdict: **APPROVE**

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

1. `agents/ticket.md` Write set-member trigger - **pass**. agents/ticket.md:137-141 adds: when the change adds a member to a set (exported-object key, `Allow` method, control in a row, enum value, list a response returns), also search for the set's name and its siblings; a test pinning the whole set (`toEqual`, `Record<keyof ...>`, count, ordered id list) depends on the change. The next sentence ("When a test depends on it, Scope states a rule for existing tests ...") puts such a test under the existing rule. Rest of the bullet is unchanged. Prose-only scenario record in implementer-3 quotes the base bullet from `origin/main:agents/ticket.md` (checked: it lists only things the change names, so a whole-`Allow` header test is not reached) and the changed bullet (which names the `Allow` case directly). The record holds.
2. `agents/spec-gate.md` Check item 2 same trigger, no contradicting statement elsewhere - **pass**. agents/spec-gate.md:48-51 adds "a member the change adds to a set, where a test that pins the whole set depends on it" and "for a set by the set's name and its siblings". Grep of agents/, commands/, pipelines/, references/, templates/ for the search list (`testid`, `storage key`, `existing tests`): only ticket.md:135 and spec-gate.md:48 state the list; implementer.md:113, suite.md:43, review.md:88, acceptance-test.md:96 refer only to "the ticket's rule for existing tests" and do not contradict.
3. CHANGELOG `## Unreleased` entry - **pass**. CHANGELOG.md:5-8; each claim matches the two prompt changes.
4. Pre-existing tests keep assertions and pass - **pass**. Diff touches no test file (`git diff --name-only`: CHANGELOG.md, agents/spec-gate.md, agents/ticket.md). `commands.unit` run in the scratch: 114 tests, OK, 37 skipped (discord.py absent).
5. No INVARIANTS.md regressions - **pass** (see below).

Chore check: no pre-existing test assertion changes; no runtime behavior changes (prompt prose only, as the ticket's Context states).

## Invariants touched

- Rules agree across agents (agents/**): **holds**. ticket.md and spec-gate.md name the same trigger (set member -> search set name and siblings; whole-set test depends on change); no other file states the list.
- Merging stays gated (agents/**): holds; no gh calls added.
- Plugin paths stay portable (agents/**): holds; no paths added.

spec-checklist: Engine invariants items 1, 4, 5 apply and hold; Contracts/Scope/Naming items have nothing to apply to (no names, constants, or out-of-scope work added).

## Lint

`commands.lint` run in the scratch: exit 0 (no changed file is in its scope).

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## Non-blocking notes

- agents/spec-gate.md:51 is 143 characters ("the unit and acceptance tests for it yourself, for a set by the set's name and its siblings. A test that depends on it and is not covered by"), and agents/ticket.md:141 is left short; the surrounding paragraphs wrap near 100. Markdown renders the same, and both files already have lines over 105 at the base, so not blocking; a rewrap would match neighbours.

## Coverage

Files reviewed: CHANGELOG.md, agents/spec-gate.md (Check item 2 in context), agents/ticket.md (Write section in context). Grepped agents/, commands/, pipelines/, references/, templates/ for other statements of the search list. LESSONS.md has no entries; CONTEXT.md Out of scope is empty; PROJECT.md Out of scope (code in other repos) not touched. Milestone `none`, so no design doc. No UI (`commands.preview` empty); UI inspection not applicable. REPO.md Review checklist: Every diff and Engine prompts sections applied; no REPO.md field, state format, or new step introduced.
