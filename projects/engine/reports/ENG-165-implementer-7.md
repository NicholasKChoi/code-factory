# ENG-165 implementer-7 (corrective pass to Re-spec 1)

- Branch eng-165-chore-type-mismatch, tip 7ccb92aac4cf6b9996c75d4e5c40271d64086ce8 (one commit on top of 8643019), base origin/main e385c63.
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-165-chore-type-mismatch
- Note: the ticket has no `## Rework` section; the newest section is `## Re-spec 1`, so I brought the branch to the rewritten Scope and Acceptance. The checkout had no origin/<branch> ref, so no own-commit check applied.

## Files touched
- agents/ticket.md: Write, Chore sentence replaced by the three-way retype rule (Bug / needs-a-design report / Feature) and the report-states-retype line; Re-spec step 3 folds a "not a Chore" finding in by the Write rule, with the standalone new-behavior `owner` Open question exception. Replacement lines wrap at about 100 columns.
- agents/spec-gate.md: item 13 clause names owner-visible script output too, and the Type pairing (Feature milestone, Bug standalone fix, `owner` standalone new behavior, otherwise unmarked). `mechanical` definition untouched.
- pipelines/standalone.md: `## ticket` Bug paragraph reads the Type in the ticket file the agent wrote, not the launch Type.
- commands/manage.md: Re-spec route Bug sentence reads the Type in the ticket file as the re-spec left it.
- CHANGELOG.md: the branch's single Unreleased entry rewritten to the end state, reread against the whole diff.

No script, test, or agents/review.md change.

## Scenarios (base prose at e385c63, changed prose)
Base `agents/ticket.md` Write: "A Chore changes no behavior the owner sees: Scope states that, and a criterion says pre-existing tests keep their assertions." There was no action for a mismatch and Re-spec mode had no leave to change Type, so all four scenarios stayed a Chore (review caught it later).
1. Standalone chore, message wrong today: changed text "Milestone `none` and the change corrects behavior that is wrong today: write a Bug under every Bug rule ...", plus "The report states the launch Type, the written Type, and the Scope change that forced it."
2. Standalone chore adding output: "Milestone `none` and the change adds new behavior: no standalone Type fits ... so it needs a design decision. Report it instead of writing it, as the sentence below says." The existing "needs a design decision ... report it instead of writing it" sentence is unchanged, so standalone.md's unchanged paragraph handles it.
3. Milestone outline launched as Chore: "A milestone ticket: write a Feature with the same Milestone."
4. Re-spec: Re-spec step 3 "A finding that the ticket is not a Chore ... rewrite the ticket with the corrected Type instead of reporting the mismatch", with the `owner` Open question exception for standalone new behavior.

## Checks
- lint (`commands.lint` bash -n and py_compile): ok; shellcheck not run (not needed, no script touched).
- unit: 113 tests OK (36 skipped, discord.py absent). Acceptance suite not run (acceptance-test's).
- No new tests, so no mutation checks; Chore, not a Bug, so no regression-at-base run. Pre-existing tests edited: none.

## Doc claims
All added sentences are in the diff of the five files above. The ones that assert behavior: standalone.md `## ticket` "judged by the Type in the ticket file it wrote, not the launch Type" and manage.md Re-spec route "the Type in the ticket file as the re-spec left it" are true because run-pass.py `ticket_type` and pr.sh already read the ticket file's Type; ticket-lint.py's Bug and Feature Milestone pairing is what the Write rule's Milestone split follows.

## Invariant check
Rules agree across agents: ticket.md, spec-gate.md item 13, and review.md's Chore bullet name the same triggers (review untouched). Upgrades, merge gating, and plugin paths: no change.

## Unverified assumptions added
None.

## Out-of-scope findings
None.

## Status
needs_review
