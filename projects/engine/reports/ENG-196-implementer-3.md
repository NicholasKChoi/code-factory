# ENG-196 implementer report 3

- Ticket: ENG-196. Branch: eng-196-chore-tag-follows-chore-test. Tip: f325ecc6e09296883fd46de7406314b2b1c23009.
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-196-chore-tag-follows-chore-test (new, no own-commit check needed).

## Files touched
- commands/manage.md: Triage recommendation: chore only when nothing a user sees changes and no pre-existing test assertion changes; milestone for any new visible behavior however small.
- agents/discovery.md: states the same chore test once after the pipeline list; a small new visible behavior is `milestone`.
- agents/retro.md: Propose: backlog item paired with a lesson is tagged by the Triage rule; visible wrong behavior is `(standalone bug)`.

## Tests
Prose only change, no tests added. `commands.unit`: 113 run, OK (36 skipped, discord.py absent). Lint: `bash -n` over scripts and migrations passed; the prose change touches no linted file. Codegen and build are unset.

## Doc claims
- discovery.md: "A `standalone chore` changes nothing the owner or a user sees (rendered output, copy, a message, owner-visible script output) and no pre-existing test assertion; a small new visible behavior is `milestone`, never `standalone chore`." Matches ticket Scope.
- retro.md: "tagged by the Triage rule in `commands/manage.md` (a fix for visible wrong behavior is `(standalone bug)`, not `(standalone chore)`)". Matches the Triage paragraph.
- manage.md Triage: edited text quoted in the diff.

## Mutation checks
None: no test, row, or assertion added or changed (mutation-items has nothing to list). Not a Bug ticket.

## Invariant check
Rules agree: the three sites state the test from agents/ticket.md Write. The ticket's grep of other sites was not redone. Merging gate untouched. No plugin paths added except a repo-relative file name in backticks inside retro.md, matching neighboring prose.

Unverified assumptions added: none. Out-of-scope findings: none.

## Verdict
verdict: needs_review
tip: f325ecc6e09296883fd46de7406314b2b1c23009
