# ENG-165 review 4

Branch eng-165-chore-type-mismatch, tip 86430194ded99c11c2dbc1f8e26c4a3ea2afe407, base origin/main (e385c63). Full review (first review of this ticket).

**Verdict: NEEDS_SPEC**

The diff does what the ticket says. The gap is in the ticket: the new author rule makes the ticket agent return a report that no manager path handles, and the ticket puts the manager side out of scope ("changing the manager's handling of a ticket agent's report"). That breaks the invariant the ticket lists, "Rules agree across agents" ("what an agent returns matches what the manager expects back"). Spec-gate-2 flagged this as a note ("Confirm once during implementation"). The implementer's report does not record checking it. I checked it, and the manager does not cope.

## Spec gaps (NEEDS_SPEC)

1. **No handler for the ticket agent's Chore-mismatch report (new item).** `agents/ticket.md` Write (new sentence, line 97-100): "do not write a Chore: report the mismatch ... as for an oversized standalone ticket". The analogy only holds on the agent side:
   - `pipelines/standalone.md:49` has a special path for one case only: "When the ticket agent reports the item as over ~400 lines or needing a design, add no row: delete the ticket file, remove the item's tag, and file its triage question". A Type-mismatch report does not match it, so the default `## ticket` step runs (`pipelines/standalone.md:20-24`). That step adds a `draft` row and removes the item from BACKLOG.md. The result is a graph row with no ticket file, and the backlog item is gone. `scripts/graph.sh` checks for a ticket file only on `status=rework` (line 59), so the add goes through. The next spec check then runs on a missing file.
   - `pipelines/milestone.md:161-167` (the "Chore for an outline that changes no visible behavior" launch) also adds `draft` rows and has no mismatch path.
2. **The spec-gate gap has no one to act on it (re-spec).** `agents/spec-gate.md:98-99` makes a mis-typed Chore a gap "naming the Type it should be". The manager sends NEEDS_SPEC to a ticket re-spec (`commands/manage.md` ~846-855). But `agents/ticket.md` Write still says "`Type` and `Milestone` come from the manager", and Re-spec mode (`agents/ticket.md` ~211-236) gives no leave to change Type. Under the new sentence, the re-spec agent reports the mismatch again instead of retyping, and no manager step retypes. So the ticket loops through needs_spec and re-spec until the cap.

**What the spec must decide:** what the manager does with a Type-mismatch report from a new-ticket launch. The paths affected are standalone, milestone outline, and re-spec. One option: retype the item and relaunch the ticket agent with the new Type, keeping the BACKLOG item and adding no row. Another: file a triage question. The spec must also decide whether a re-spec may change `Type` when a spec-gate gap names it.

The fix needs `pipelines/standalone.md` `## ticket` and `pipelines/milestone.md` `## 3 tickets` brought into Scope, and possibly `commands/manage.md` needs_spec handling and `agents/ticket.md` Re-spec mode. **Who decides:** the ticket author on re-spec. Lifting the Out of scope line is an engine design choice that stays within the source issue's prevention aim. Escalate to the owner only if the issue (#217) was meant to exclude manager changes.

## Blocking findings

None against the code as specced. The NEEDS_SPEC above is the only blocker.

## Acceptance criteria

- `agents/ticket.md` Write states the Chore-mismatch report with Bug/Feature and does not write a Chore: **pass** (agents/ticket.md:97-100).
- `agents/spec-gate.md` Check states the gap naming the correct Type; `mechanical` definition unchanged: **pass** (agents/spec-gate.md:98-99; Report back lines 127-134 untouched in the diff).
- Agreement with `agents/review.md` Chore bullet; review.md untouched: **pass**. Both name owner-visible behavior and a pre-existing assertion. review.md is not in `git diff --name-only`. Note: spec-gate's list ("rendered output, a message, or a pre-existing assertion") leaves out ticket.md's "owner-visible script output". The ticket dictated that wording, so this is not blocking.
- Prose only, no script or test touched; `bash -n` and lint pass: **pass**. Changed files are CHANGELOG.md, agents/spec-gate.md, and agents/ticket.md. I ran `commands.lint` and it exited 0 with no output.
- CHANGELOG `## Unreleased` entry: **pass** (CHANGELOG.md:5).
- No INVARIANTS.md regressions: **fail**. See below.

Chore type check: no owner-visible product behavior changes, and no pre-existing test assertion changes (no test is touched). Pass.

## Invariants touched

- Rules agree across agents (agents/**, pipelines/**): **does not hold**. The ticket agent's new return (a mismatch report with no ticket) has no matching manager expectation in pipelines/standalone.md or pipelines/milestone.md (Spec gap 1). The spec-gate gap has no actor allowed to retype (Spec gap 2). The rule statements themselves agree with review.md and templates/ticket.md.
- State upgrades are never skipped: holds (no template, migration, or state change).
- Merging stays gated: holds (no gh pr call added).
- Plugin paths stay portable: holds (no paths added).

## spec-checklist

Contracts, Scope, and Naming: ok; nothing out of scope is implemented. Engine invariants item 1 is the same finding as above. The other items are n/a.

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## Non-blocking notes

- agents/ticket.md:97 and :100 run past the file's ~100-column wrap (about 110 and 150 characters). Nearby lines wrap at ~100, with one longer line before this change at :101. Reflow when the re-spec lands.
- The implementer's Doc claims cover both new sentences, and both read true against the ticket Scope. The CHANGELOG sentence "Review's Chore check stays as the backstop" is true (agents/review.md:117-120).

## Coverage

- Reviewed: CHANGELOG.md, agents/spec-gate.md, and agents/ticket.md in the diff. For context: agents/review.md Chore bullet, templates/ticket.md Type, pipelines/standalone.md, pipelines/milestone.md, commands/manage.md (Owner answers, needs_spec and re-spec), and scripts/graph.sh row checks.
- Mutation record: n/a. No tests were added or changed. This is a Chore, not a Bug.
- UI inspection: not run (`commands.preview` is empty; no UI).
- LSP: not used (prose diff).
- REVIEW.md: none at repo root. The REPO.md Review checklist "Every diff" and "Engine prompts" sections were applied. That "Engine prompts" section's step ("a step that reads a file no one writes, or a status no one sets") is what found gap 1.
