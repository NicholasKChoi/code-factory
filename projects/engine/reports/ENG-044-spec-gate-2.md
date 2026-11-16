# ENG-044 spec gate 2

Verdict: READY

Read at origin/main: commands/manage.md Batch gate steps 1, 2, 4; agents/rebase.md; tests/acceptance/test_checkout.py (CheckoutCase helpers, SimplifyRebaseUpTest); CHANGELOG.md; REPO.md criticalPaths; INVARIANTS.md. No scratch checkout; judged from file reads. I did not re-run the ticket's prototype.

## Gap 1 to 4 of gate 1, status

1. Premise (step 1 already stops a differing copy): fixed. Context now explains why a differing-patch-id copy passes step 1 (the check compares each task only with its own pre-call list; a copy taken onto the upper's own changes differs from the start; a lower amended after the copy changes the lower's pre-call list first).
2. No operational definition of "own commits only": fixed. The rule is now the observable one (`<lower>..<upper>` lists only the upper's own commits after the rebase; a non-zero exit means abort and stop).
3. Outcome left to git: fixed. Three sub-cases (identical, context, conflict) each have a fixed outcome.
4. Construction: fixed. The ticket gives the construction and asserts the preconditions (copy in the `git cherry` `+` list, both syncs exit 0 printing `updated`, own-commit lists unchanged).

## Checks

All pass. Grounding: SimplifyRebaseUpTest, `origin_clone`, `push_from`, `task`, `fetch`, `p`, `head`, `ok` exist. manage.md step 2 has the `merge-base`, `checkout.sh fetch`, `rebase --onto` sequence and today names a stop only for a non-zero `checkout.sh fetch`, as the ticket says. agents/rebase.md step 2 and its Conflicts paragraph (abort and report) agree with the new rule; step 4's re-check does not contradict it.

Existing tests: no test reads manage.md text, and the change adds no script change, so none depend on it. Risk standard fits (prose and a test; no criticalPaths symbol touched). On merge `none` is correct. The unverified assumptions about git's rebase behavior are listed and observed. Open questions: none. Diagram present.

## Notes

- AC 6 and the Context call the ENG-044 case "step 2 conflict stop"; the manager-side handling is prose that no test exercises. That is acceptable for a Chore, and review confirms it by reading.
- The ticket's Source cites a BACKLOG item; it is absent from the main-branch BACKLOG.md I read, but the previous gate found it on the state branch. No action.
- Context sub-case: the implementer should confirm the "context" copy truly has a different patch-id (the ticket asserts this as a precondition, so a wrong construction fails loudly).
