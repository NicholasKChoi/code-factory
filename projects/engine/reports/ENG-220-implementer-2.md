# ENG-220 implementer report

- Ticket: ENG-220, branch eng-220-lesson-migration-number-and-stateversion-assert. No branch exists and I created none: nothing to commit.
- Checkout, tip: none.

## Findings

The ticket's Scope says it changes no code-repo file. Its only change is an entry appended to `$FACTORY_DIR/LESSONS.md`, which sits in the state dir, applied by the manager on merge (On merge field). A task branch off main would carry zero commits, so there is no tip to hand to review. I wrote no code, ran no tests, and made no mutation checks, because none apply.

The source text exists and is unambiguous: `projects/engine/retros/20261201.md` lines 209-217, Pattern 5, Proposal (repo). It carries the rule, `Why:`, `Paths: migrations/**, tests/acceptance/test_*migration*.py, templates/REPO.md`, and `Retire when:`. The manager can append it verbatim to LESSONS.md.

Note: the retro's proposal text uses ticket ids in the Why line. LESSONS.md is a state file, not a shipped artifact, so that is allowed.

Codegen, build, lint: not run, no code change.

## Gap

- The ticket's Scope and On merge describe a state-dir-only change with no code-repo diff, so the implementer pipeline cannot produce a branch, tip, or review diff. Route it as a manager-applied LESSONS.md edit, or give the ticket a code-repo file to change. [mechanical]

## Out-of-scope findings

None.

## Verdict
verdict: needs_spec
reason: ticket changes only the state-dir LESSONS.md (manager applies on merge); no code-repo change, so no branch commit is possible
