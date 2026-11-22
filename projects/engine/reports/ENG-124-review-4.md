# ENG-124 review-4

Branch eng-124-mutation-check-rejected-alternative, tip bcbf768ea81f74fb7fc6221972ed0b1b6430d7f2, base origin/main. Full review (not delta mode).

**Verdict: APPROVE**

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

1. common.md Tests requires a rejected-alternative mutation, written as a working implementation, per stated choice, plus a base-behavior mutation on a Bug ticket. **pass**. The new paragraph is at references/common.md:202-206 and uses the ticket's four example choices word for word.
2. implementer.md and acceptance-test.md Report back each name the alternative substituted per stated choice, and the Unit tests paragraph does not contradict common.md. **pass**. See agents/implementer.md:146, agents/acceptance-test.md:91-92, and agents/implementer.md:75-77, which restates the rule and points to "(common.md, Tests)". The acceptance-spec paragraph and the Bug regression-at-base paragraph are unchanged.
3. No agent, command, pipeline, reference, or doc states the mutation rule in a way the change makes untrue. **pass**. I grepped `agents/ commands/ pipelines/ references/ docs/ README.md` for mutation and break. The other mentions only consume or check the record or the criterion: review.md:44,175; spec-gate.md:89; ticket.md:147,174,182-183; common.md:137. None contradicts the new rule. agents/acceptance-test.md:72-78 (Run) does not repeat the rule, but acceptance-test loads common.md and its Report back now asks for the alternative, so nothing there is untrue (see notes).
4. Tests pass and no test asserts prompt wording. **pass** for bot/tests: I ran it at the tip and got 114 OK, 37 skipped (discord.py absent). The diff touches no test file. For tests/acceptance, the implementer reports 551 OK. I did not run it because that suite belongs to the acceptance-test role, and a prose-only diff cannot affect it.
5. No INVARIANTS.md regressions. **pass** (see below).

Chore check: the diff is prompt prose plus a CHANGELOG entry. No behavior the owner sees changes, and no test assertion changes.

## Invariants touched

- Rules agree across agents (agents/**, references/**): **holds**. The rule is stated in full once in common.md. implementer.md paraphrases it consistently and points to common.md. Both Report back items carry the same added sentence.
- Merging stays gated: no gh calls added. **Holds.**
- Plugin paths stay portable: no paths added. **Holds.**
- State upgrades and No owner answer is lost: the diff touches none of their paths.

## Spec checklist

- Key surfaces: no field, verdict, or schema names changed.
- Scope: nothing out of scope was implemented. Running mutation checks in a scratch checkout, keying the report by break, scripts, and changes to review's checks were all left alone.
- Open questions: PROJECT.md lists none, so no invented constants.
- Engine invariants: same as the invariants above.

## REPO.md review checklist

- Every diff: no REPO.md field or state format changed, so no migration is needed. No `${CLAUDE_PLUGIN_ROOT}` paths are involved. The cross-agent rule grep is done (criterion 3). CHANGELOG has an Unreleased entry.
- Engine prompts: the new step is run by the implementer and acceptance-test, both of which load common.md. It reads and writes nothing new and works headless.
- Scripts, Bot, Hook: not touched.

## Lint

`commands.lint`: OK, and shellcheck was present. No issues.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Doc claims

The implementer's Doc claims entry says only "all added sentences restate the ticket's Scope", not each sentence quoted. I checked each added sentence against the ticket Scope and the files it names, and all are accurate. The CHANGELOG entry (CHANGELOG.md:5-7) matches the whole branch diff: the rule, both reports naming the alternative, and the Bug clause.

## Non-blocking notes

1. references/common.md:204-205 says "A test that only catches broken input still passes under the realistic wrong implementation." Taken literally this overstates the case, since such a test may happen to catch the alternative too. "can still pass" would be exact. It is the rationale sentence, not the rule, so readers will not be misled about what to do.
2. CHANGELOG.md:8 has a blank line between the new entry and the next one, while the rest of the Unreleased list has none (CHANGELOG.md:9-29). In Markdown this turns the whole list into a loose list. Drop the blank line if the branch is touched again.
3. The Bug-ticket clause ("one mutation reproduces the base's behavior") has no matching Report back item in acceptance-test.md. The implementer's existing Bug regression-at-base record (implementer.md:139-140) covers it for the implementer. A possible follow-up, outside this ticket's scope.
4. The acceptance-test Run paragraph (agents/acceptance-test.md:72-78) does not restate the rule, while implementer.md:75-77 does. This is not a contradiction because common.md is loaded, but the two agents' mutation paragraphs are no longer parallel.
5. implementer.md:76 says "one break is" while common.md:203 says "at least one mutation". Read together with the pointer to common.md this is consistent, but "at least one" in both places would remove any reading of exactly one.

## Coverage

- Files reviewed: references/common.md, agents/implementer.md, agents/acceptance-test.md, CHANGELOG.md (the full diff).
- Also read for consistency: agents/review.md, agents/spec-gate.md, and agents/ticket.md (the mutation and break mentions), and the docs/ and README.md grep, which found nothing.
- Not reviewed: nothing.
