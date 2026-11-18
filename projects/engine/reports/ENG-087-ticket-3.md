# ENG-087 ticket author (report 3, re-spec)

**Ticket**: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-087-implementer-runs-own-acceptance-specs.md
**ticket-lint**: exit 0, no errors.

## Summary

ENG-087 "Implementer runs and mutation-checks the acceptance specs its ticket makes it write" (Chore, component agents, Risk standard, 0 business-logic LOC, prose only in `agents/implementer.md`, `agents/acceptance-test.md`, `commands/manage.md`, `references/common.md`, plus CHANGELOG). Depends on none. Re-spec 1 folds in all three spec-gate-2 Gaps and the Invariants note:

1. acceptance-test.md: a new Scope bullet and criterion. Acceptance-test reads the specs the diff already adds or edits, does not duplicate a criterion they cover, writes only for what they leave uncovered, and runs them in its Run. Its post-review run is unchanged.
2. Single-file run: the implementer runs `commands.acceptanceSetup` when it is set, then the one spec file with the harness's single-file invocation, derived from `commands.acceptance` and the nearest existing spec, under `timeout`. A spec with no derivable invocation, or a harness that cannot be provisioned, is a blocker. This is reflected in the common.md exception and Report back criteria.
3. Criterion 4 is now a read-each check over named sections: manage.md skip rules, review.md "Acceptance-test owns test authoring" and "Run no acceptance ... tests", acceptance-test.md Checkout and Out of scope, and implementer.md Clean-before-handoff step 4. Scope names the manage.md statement that becomes untrue ("no other gate runs acceptance specs, so a skipped one merges unverified"). It states what the new reason must say, not the gate's verbatim sentence, per the rule against dictated wording.
4. Invariants now includes "Plugin paths stay portable".

I verified the quoted text at origin/main (fetched): implementer.md Unit tests and Clean-before-handoff step 4, acceptance-test.md Write/Out of scope/Run, manage.md never-skip paragraph, review.md two statements.

Changed criteria are tagged `(respec 1)`. A `## Re-spec 1 - 2026-11-17` section was appended. No branch work exists (TASK-GRAPH row has no branch).

## Diagrams

None. The ticket has the "no diagram required" line.

## Open questions

none

## Overlap

None found. Spec-gate notes ENG-088 touches simplify only.
