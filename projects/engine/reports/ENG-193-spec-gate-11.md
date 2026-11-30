# ENG-193 spec-gate 11

Base origin/main (691e430). Lint: no errors. Warnings: sibling-overlap with ENG-180, 183, 184, 185, 186, 187, 195, 197, 198 and 202 on README.md, docs/guide.md, manage.md and others. All are prose edits to different sections, and ENG-193 only checks `docs/guide.md`. They can run in parallel. The review-only warnings (criteria 1, 5, 6) fall under the prose-only Bug exception, since the text is not runnable.

## Notes

- Scope says "where it now says bare `shellSetup`" and "the two BLOCKER bullets ... are folded into one". At origin/main `agents/acceptance-test.md` has no bare `shellSetup`, and `agents/suite.md` has a single BLOCKER bullet (line 55). The ticket describes the prior branch's state, as Re-spec 3 says. The implementer must start from that branch, and on a fresh base the two edits are no-ops or already met.
- Grounding checks out at base:
  - `suite.md` step 3 runs the setup only "if the unit suite needs it".
  - The implementer's acceptance-spec paragraph says "never skip it silently".
  - `common.md` lines 141 and 224 describe setup and the spec run as separate steps.
  - REPO.md `## Tooling gaps` names discord.py.
- The exception clause ("permitted skip") is stated once, in `common.md` Tests. The other three agents point at it, and Scope lists every statement site, so item 17 is met.
- Risk standard is fine: prose only, with no criticalPaths symbol changed.

## Verdict

verdict: READY
