# spec-gate and ticket: hold a high-risk ticket to tech-lead's untested-hotspot bar before it is built

Confidence: standard. Source: engine retro 2026-11-16, pattern 2.

## Problem

`agents/tech-lead.md` Untested hotspots requires a test "that fails if that logic breaks" for every
Review focus entry and returns `NEEDS_SPEC - no PRs opened` without one. Spec-gate has no matching
check, so a high-risk ticket can be READY, built, reviewed, simplified, and suite-tested, and only then
be sent back for a test it could have named at the start.

Twice in the engine project, both on prompt-prose changes that decide an unattended action:

- ENG-049: prose in manage.md decided whether an unattended pass treats CI as green before
  `gh pr merge --admin`. Tech-lead returned NEEDS_SPEC after two implementer passes and three reviews.
  The fix moved the decision into `scripts/checks-evidence.sh` with eight acceptance cases (Re-spec 3,
  Rework 3, then Rework 4).
- ENG-051: prose decided which migrations run unattended and whether another manager holds the repo.
  Tech-lead returned NEEDS_SPEC and cited "the ENG-049 precedent". The fix moved it into
  `scripts/upgrade-plan.sh` (Re-spec 4), and the new script's contract then took Re-specs 5 to 7.

`agents/ticket.md` Write already says "Logic a reviewer would have to check by eye (a `criticalPaths`
symbol, ordering, an error or edge path) gets a criterion naming the case a test must cover and the
break it must catch". The ENG-051 ticket met it with criteria that review checks by reading, on the
ground that the repo has no harness for manager prompts, and spec-gate 4 accepted that in its Notes
("can only be checked by review reading manage.md") and returned READY. Ten Bug tickets in the same
window give "no test reads manage.md prose" as the reason gates missed a defect.

## Suggested edit

`agents/spec-gate.md`, Check, new item 16, after 15 (Unverified assumptions):

```diff
+16. **Hotspots have a test.** For a `high` risk ticket, list the logic tech-lead would put under
+   Review focus: each decision the change adds or alters on a `criticalPaths` symbol, on the order of
+   operations, or in front of an action nobody watches and a revert does not undo (a merge, a push,
+   a deletion, a rewrite of shared state). Each has a criterion naming a test that fails when it
+   breaks. A criterion met only by a reviewer reading the change is a gap. When the logic lives in
+   text no test can run (a prompt, a config, a doc), the gap's proposed fix is to move the decision
+   into code the text calls, with the test on that code, or an `owner` gap asking to waive it.
```

`agents/ticket.md`, Write, extend the "Logic a reviewer would have to check by eye" bullet:

```diff
+  On a `high` risk ticket "review reads it" does not meet this: when the logic would live in text no
+  test can run, Scope puts the decision in code the text calls (a script with its arguments, output
+  lines, and exit codes stated) and the criterion names the test on that code.
```

`agents/tech-lead.md` is unchanged; it stays the backstop.

## Would it have stopped each occurrence

- ENG-049: gate 1 or 2 would have returned the checks-evidence decision as a gap, before the first
  implementer pass. Saves two implementer passes, three reviews, a simplify, a suite, and a tech-lead run.
- ENG-051: gate 1 would have returned the stop rule and repo guard. Re-spec 4 disappears and the script
  contract of Re-spec 5 is specified in the first rounds, with no built branch to rework.

Side effect: more high-risk prose tickets gain a small script and an acceptance file. An owner who
prefers prose for a given decision answers the `owner` gap once.
