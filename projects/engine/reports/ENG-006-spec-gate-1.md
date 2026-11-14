# ENG-006 spec-gate report 1

Base: origin/main (d0b15a2). ENG-003 to ENG-005 are still draft, so `scripts/checkout.sh` does not exist yet; behavior was checked against design/M1.md and the sibling tickets.

## Verdict: NEEDS_SPEC

## Gaps

1. **Acceptance criteria (first bullet) and Scope item 1 / manage.md criterion - the grep criterion contradicts what Scope requires - an implementer would have to break one of them - proposed fix.**
   The first criterion requires `git grep -nE "git worktree (add|remove|prune)" -- agents commands pipelines references docs` to find nothing. Scope item 1 and the `Checkouts` criterion require common.md to state "never `git worktree add`". Scope item 2 and the manage.md criterion also have the manager's section say no step runs `git worktree prune`. Both of those statements match the regex, so the end state cannot satisfy the criterion. The second sentence of the same bullet has a similar problem. Remaining `worktree` matches must be about the state dir, `isolation: worktree`, or a legacy handoff, but `commands/init.md:8` ("Run from the repo's main checkout or any worktree") and `commands/upgrade.md:8` ("or any worktree") are none of those. They describe where the owner runs the command and correctly stay.
   Proposed rewrite: "No prompt or doc instructs an agent to create or remove a checkout with git directly: the only matches of `git worktree (add|remove|prune)` under the five paths are prohibitions (common.md's never-`git worktree add` rule; no-`prune` wording in manage.md). Remaining `worktree` matches are about the state dir, `isolation: worktree`, a legacy handoff, or where the owner runs init or upgrade from (a user's own worktree of the code repo)." Alternatively, word the prohibition without the literal command ("never create a checkout with git's worktree command") and keep the regex criterion, adding the `init.md:8` and `upgrade.md:8` case to the allowed list either way.

## Checked and fine

- Grounded scope: every file and the quoted lines exist at origin/main (`common.md` Worktree safety lines 69-81, `manage.md` `### Worktrees` at 417 and the Batch gate Simplify bullet, `tech-lead.md` lines 19-20 and 64, `ticket.md:136-138`, `acceptance-test.md`, debug pipeline line 47, `guide.md:133-134`, `init.md:54`). The 13 named agents are the ones whose grep matches, plus tech-lead.
- A grep of agents, commands, pipelines, references, docs, README, templates, scripts, hook, and bot finds no other statement of the checkout model. `README.md` has no worktree text. `templates/REPO.md` is owned by ENG-005 (its item 4), so there is no overlap.
- Existing tests: `bot/tests` and the other non-prompt dirs read no prompt text (only comments in `bot/intake.py` and `templates/QUESTIONS.md` mention `manage.md`). `tests/acceptance` does not exist at base. The ticket's rule for a test that does read prompt text is adequate.
- No open question, Risk `high` is right (invariants, order of operations), dependencies are stated, the size is under the cap, diagrams are present, `On merge: none` is valid, and the schema-library check does not apply. Unverified assumptions cover the sandbox write/push and the scratch push.
- No throwaway work against other tickets: ENG-003 to ENG-005 write scripts and the template only.

## Notes

- The "Existing tests" paragraph mentions `tests/acceptance`, which does not exist at base. It is harmless, but it could say "when it exists".
- `agents/review.md:29` diffs `<approved-tip>..HEAD`. This works in a scratch that has the branch fetched, so no change is needed. Reviewers may want it checked when they run the consistency pass.
- `docs/guide.md:130-134` contains state-dir worktree sentences that must stay. The implementer should edit only line 133-134.
