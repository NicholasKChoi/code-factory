# ENG-060 spec gate 1

**Verdict**: NEEDS_SPEC

Read at origin/main: commands/manage.md Batch gate (lines 883-1030), scripts/checkout.sh (reconcile, guard_replay, origin handling).

## Gaps

1. **Scope step 4 / Diagram - the comparison baseline is wrong - an implementer would build a check that still stops the scenario.** The ticket compares origin's head with `openPRs.<PR>.headSha` and calls that "moved since step 1". But step 1's sync does not update `headSha`: it records only the row's branch tip. `headSha` is written only after a tech-lead push, a babysitter FIXED, or a rebase-agent rewrite. When origin moved without a record (an owner push, or a babysitter push whose record was missed), step 1's sync fast-forwards the branch onto the new origin head and `headSha` stays stale. Simplify then rewrites the upper branch. Step 4 sees origin differing from `headSha`, runs `checkout.sh task`, and gets the same exit 4 this ticket fixes, although origin has not moved since step 1. Proposed fix: state the baseline as origin's head as step 1 left it. Step 1 would record each update task's `origin/<branch>` after the sync (`git -C <task checkout> rev-parse origin/<branch>`, which a sync call has just fetched). Step 4 would compare `git ls-remote origin <branch>` to that. Equal: no move. Or keep `headSha`, but say explicitly that an origin head that differs from it still goes through `checkout.sh` and may stop, and drop "moved since step 1" from the wording. The first option matches the owner's Q56 A intent ("origin unmoved") and the scenarios.
2. **Acceptance criteria 1 and 2 - the scenarios name only `headSha` as the baseline.** They need updating to match whichever baseline gap 1 settles on. Add a scenario: origin moved before step 1 and the sync pulled it in, with `headSha` stale and the branch then rewritten by simplify. It must say whether the outcome is no move (baseline option 1) or a human-stop (option 2).
3. **Unverified assumptions: `none` - not accurate.** The happy path rests on a platform behavior the prose cannot test: `git ls-remote origin <branch>` in a task checkout reads the real origin's current branch head. The checkout's origin url comes from the code repo's origin. Also, `ls-remote` prints nothing for a missing branch. List these. The unreadable case (failed call, empty output) is already covered by criterion 3; say that empty output counts as unreadable.

## Notes

- Q56 is not in the engine QUESTIONS.md; I could not confirm the owner answer from the file. Check that it is archived somewhere.
- Grounding checks pass. The step 4 "expected guard stop" text, the step 2 "(exit 4)" sentence, and the step 1 guard-stop text all exist as quoted. The grep of agents/, pipelines/, references/ found no other statement that a simplify rewrite stops the re-check; scripts/checkout.sh comments describe only the guard. Docs and the CHANGELOG entry are in Scope.
- The risk of `high` is fine (control loop). On merge `none` is fine. Size is fine. Input validation does not apply.
- The criterion "tests are unchanged" is satisfied trivially; fine.
- Skipping `checkout.sh task` also skips the own-commit check and the fetch. That is intended; the prose could say so in one line.
