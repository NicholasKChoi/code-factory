# ENG-022 docs report 1

- Ticket: ENG-022. Branch: eng-022-common-project-dir-exception. Tip: de3743a885572873ae1e2d4173534a969b52cf79
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-022-common-project-dir-exception

## Docs touched
- references/common.md: exception to the "both paths required" rule for discovery.
- CHANGELOG.md: `## Unreleased` entry.

## Doc claims
- "The one exception is the discovery agent: the first run from `/code-factory:init` has no project and passes no `PROJECT_DIR`." True: agents/discovery.md line 11 ("PROJECT_DIR (optional: a first run from /code-factory:init has no project and passes none)").
- "Discovery then skips the profile-table loads that need it (`$PROJECT_DIR/PROJECT.md` and `$PROJECT_DIR/design/<milestone>.md`)." Follows from the exception: both table rows are paths under PROJECT_DIR. discovery.md itself does not name them; it only says to make no checkout.sh call without PROJECT_DIR (line 75).
- "A missing `FACTORY_DIR` still stops every agent, and every other agent still stops without `PROJECT_DIR`." This is the unchanged first sentence of the rule; discovery.md is the only agent that marks PROJECT_DIR optional.
- CHANGELOG entry restates the above.

## Removed claims
None. The sentence "If either is missing ... stop and report that" is kept and qualified.

## CONTEXT.md Design docs rows
None.

## Checks
- Lint: not run. It checks only scripts and python, and no code changed.
- Codegen: not configured.
- Links: no links added.
- Search of agents/, commands/, pipelines/, docs/, README.md, references/ for "both paths required" or paraphrases found only common.md. commands/manage.md:34 concerns a nonexistent PROJECT_DIR, which is a different case.

## Out-of-scope findings
- Nit: the design-table row (designer, planner, ticket, spec-gate, implementer, review) never lists discovery, so discovery never loaded it. The design-row mention in the exception is harmless.

Status: needs_review
