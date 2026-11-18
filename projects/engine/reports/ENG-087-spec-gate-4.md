# ENG-087 spec-gate (report 4)

**Verdict: READY**

Read at origin/main. The three gaps in report 2 (acceptance-test split, single-file run rule, stale manage.md reason) are each closed by the re-spec.

## Checks
- Grounded scope: the quoted text matches the base.
  - implementer.md line 64 (forbid sentence), lines 76-88 (regress-<id> paragraph) and Clean-before-handoff step 4.
  - common.md line 132 (Processes exception).
  - acceptance-test.md Write ("Cover exactly"), Out of scope, Run (setup, then existing tests) and Checkout.
  - manage.md lines 602-604 (never-skip reason).
  - review.md lines 12 and 42.
- `commands.acceptanceSetup` is a real REPO.md field (templates/REPO.md line 23).
- Criteria are all doc-wording or read-each checks. None is a search over code, and none pins a count or list.
- Open questions: none. Dependencies: none (ENG-081 is integrated).
- Invariants: all three relevant entries are named (Rules agree across agents, Merging stays gated, Plugin paths stay portable).
- Risk `standard` is correct. No criticalPaths entry (scripts and bot only) or strongModelTrigger is touched.
- Docs: README.md and docs/guide.md only describe acceptance-test generically and do not contradict the change. Every other statement that does is in Scope: common.md, implementer.md, acceptance-test.md, manage.md, review.md.
- Input validation, unverified assumptions, On merge (`none`), migration (no REPO.md field or state format change): not applicable or fine.
- Throwaway work: no other open ticket rewrites this prose.
- Untested hotspots: not required, since Risk is `standard`.

## Notes (non-blocking)
- docs/guide.md line 233 describes acceptance-test as "harness tests for the acceptance criteria". This is still accurate, so no change is needed.
- The Chore has no regression test, so criteria 2 to 4 rest on review reading the prose. That is acceptable for prose-only text.
