# ENG-067 spec-gate 1

Verdict: NEEDS_SPEC

Read at origin/main. Grounded: the "in parallel" wording exists at pipelines/standalone.md `## ticket` and pipelines/docs.md `## ticket`. manage.md run step 0 (the "standalone pipeline's ticket stage ... docs pipeline's" paragraph) has no launch-order wording, so it only needs to agree. The grep for other "ticket agents in parallel" statements finds none beyond those two files (milestone.md:124 is out of scope). No test or script depends on the wording (git grep of tests/ and scripts/ found nothing). Risk `standard` is right (none of the four REPO.md criticalPaths apply). Invariants, Depends-on, On merge, Unverified assumptions and the prose-only criterion form match agents/ticket.md.

## Gaps

1. Scope / criteria, overlap found while exploring - "a ticket agent reporting an overlap it found while exploring is routed the same way" is undefined. Under the old parallel launch, the other ticket may already be written or still in flight, so an implementer would guess between relaunching, a Depends on edit, or dropping the item. Fix: state the action. For example: the agent writes no ticket and reports the sibling item or ticket it overlaps; the manager relaunches it after that sibling's agent finishes, passing the sibling's ticket path. Add a criterion for it.
2. Scope, ordering across pipelines - "BACKLOG.md order" conflicts with manage.md step 0, which runs standalone items first and docs items second ("one pass" is also stated). An implementer would guess between BACKLOG order across both kinds and standalone-then-docs. Fix: pick one and state it in both pipeline files.
3. Scope, unknown-file items - "launch it after the items ahead of it" is ambiguous: after all of them, or only the ones that share a file? It is also silent on whether later items that name a file must wait for the unknown-file item. Fix: the unknown-file item launches after every item ahead of it has written its ticket, and every item behind it that names a file waits on it only if... (state the rule; the simplest is that the unknown-file item is a barrier for all later items). Make criterion 3 check that rule.
4. agents/ticket.md - a sibling written earlier in the pass is a `draft` row with no branch. The existing Explore-first paragraph reads a Depends-on task at its branch tip, which does not exist for the sibling. The ticket cites that paragraph as precedent ("as it already does for a not-integrated Depends-on"), but the code at the sibling's end state has to come from the sibling ticket's Scope. Fix: say the agent reads the sibling ticket file (not a branch) and takes the changed section's end state from its Scope, reading origin/<base> for everything else. Also say that a `Depends on` between two standalone rows makes the second wait for the first to be `integrated` (standalone.md delivery), which is the intended cost.

## Notes

- manage.md line ~165 ("Launch parallel agents together in one message") is a general rule. Say in the pipeline files that the ticket stage's same-file launches are the exception, so the two rules do not read as conflicting.
- Confirm that scripts/graph accepts a `dependsOn` from a Milestone `none` row to another draft `none` row (not checked here).
- ENG-068 also edits agents/ticket.md Write. Different section, so no throwaway overlap, but expect a trivial rebase.
