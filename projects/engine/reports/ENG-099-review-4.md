# ENG-099 review 4

**Verdict**: REQUEST CHANGES

Branch eng-099-auto-merge-gh-pr-ready-failure, tip dba5db5, diff `origin/main...HEAD` (base 2b7c22d).
Scratch: worktrees/review-eng-099-auto-merge-gh-pr-ready-failure (removed after this report).

## Blocking findings

1. commands/manage.md:1477-1479 - invariant (Rules agree across agents) - (text) - Auto-merge has three
   callers (manage.md:1318). The diff added `gh pr ready` to the decline-logging enumeration of two of
   them, Batch gate step 5 (manage.md:1233) and the open-PR pass step 5 (manage.md:1010-1011). The third,
   babysit GREEN, still says to log a decline "if it does not or its commit message preparation or merge
   fails". A `gh pr ready` failure is neither a preparation failure nor a `gh pr merge` failure (the new
   Decline line bullet, manage.md:1420-1422, now lists the three separately). So next to its two
   updated siblings, the babysit statement reads as excluding that case. It is the same statement as
   Batch gate step 5 before the diff, and the ticket's Scope makes "a statement the new rule ... leaves
   wrong" part of this task. Direction: replace the paragraph with exactly:

   "On GREEN, with `autoMerge.maxMergeRisk` set, merge the PR, pinned per Auto-merge (Head pin), if it
   qualifies under Auto-merge, or log its decline per Auto-merge (Decline line) if it does not or its
   commit message preparation, `gh pr ready`, or merge fails. Never merge or un-draft outside Auto-merge."

   Facts that must survive: the paragraph applies only with `maxMergeRisk` set; the pin comes from Head
   pin; the merge happens only when the PR qualifies; a non-qualifying PR and a preparation or merge
   failure are logged per Decline line; and no merge or un-draft happens outside Auto-merge. Then add the
   new clause to the same wording in the CHANGELOG bullet only if the bullet comes to list callers (it
   does not now, so no CHANGELOG change is needed).

## Spec gaps

None.

## Acceptance criteria

- Auto-merge states a non-denial `gh pr ready` failure logs `merge-failed`, keeps current state, and runs no `gh pr merge` and no retry: **pass** (manage.md:1352-1356).
- Decline line `merge-failed` definition covers a `gh pr ready` failure and gives its detail: **pass** (manage.md:1406, 1420-1425: first line of that call's stderr).
- No statement in commands/ or pipelines/ says or implies a PR whose `gh pr ready` failed is ready or that `gh pr merge` ran; Open-PR pass step 5 and Batch gate step 5 agree: **pass** for the letter (manage.md:1010-1015, 1233, 1369-1373; grep of agents/, commands/, pipelines/, references/, docs/, templates/ finds no other contradicting statement). The third caller, babysit GREEN, is left inconsistent with the other two (blocking finding 1).
- A permission denial of `gh pr ready` is still handled by the permission paragraph: **pass**. The new sentence excludes the denial explicitly, and the permission paragraph (manage.md:1437-1440) is unchanged.
- Chore, no behavior change; only manage.md and CHANGELOG.md change; no script or test file: **pass** (`git diff --stat`: CHANGELOG.md, commands/manage.md). The prose writes down the intended behavior the ticket's Context states. No pre-existing test edited.
- CHANGELOG `## Unreleased` bullet: **pass**. Reread against the whole diff: each clause the bullet states is in the diff and it claims nothing extra. It does not mention the `stack` effect, which is an omission and not an overclaim.
- No INVARIANTS.md regressions: **fail** pending finding 1 (Rules agree across agents). Merging stays gated holds.
- `bash -n`, `shellcheck -S warning`, acceptance passes: lint **pass** (I ran `commands.lint` and it exited 0). Acceptance is **unverified by me** because review does not run it. The implementer reports 435 OK. By reading, every `PROSE` pin in tests/acceptance/test_merge_message.py:419-443 is still present verbatim in the Auto-merge section, and the prepare-before-ready and merge-before-clean ordering is unchanged.

## Invariants touched

- Rules agree across agents (commands/manage.md): **does not hold** until finding 1 is fixed. All other statements of the rule agree: the exit 0 bullet, the preparation-failure bullet (the stack effect is stated the same way, "as for a Failed merge"), the Failed merge paragraph, the Decline line intro and bullet, the end-of-Auto-merge paragraph, Open-PR pass step 5, and Batch gate step 5.
- Merging stays gated: holds. The diff adds no gh call and no new path; it only says that `gh pr merge` does *not* run after a failed ready.
- Plugin paths stay portable: holds (no paths added).

## Spec checklist

- Key surfaces names: no surface changed. `merge-failed`, Decline line, and `stack` match the existing names.
- Out of scope: no script, no logging/listing/handoff change, and no permission handling change. Holds.
- No invented constant: holds.
- Naming: n/a.
- Engine invariants: rule agreement is finding 1. No new gh call. No plugin path.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- manage.md:1011 and 1015 now run past 120 characters. The surrounding step reflowed only partly ("...; with `questionBoard` true it becomes a" and "...The drive still ends on **milestone close**."). manage.md already has long lines elsewhere (1368, 1437-1440), so this is not a rule violation, but a reflow of step 5 to the neighbouring ~100-column wrap would read better.
- Spec-gate's optional `PROSE` row for the new sentence was not added. That is allowed for a standard Chore.

## UI inspection

Not run: `commands.preview` is empty, and the diff changes no UI.

## Coverage

- Files reviewed: commands/manage.md (the Auto-merge section in full, Open-PR pass step 5, Batch gate step 5, babysit GREEN, and the Rules section) and CHANGELOG.md.
- Readers grepped across agents/, commands/, pipelines/, references/, docs/, templates/, README.md for `merge-failed`, `gh pr ready`, `Failed merge`, `un-draft`, `re-draft`, and `ready for review`.
- Read tests/acceptance/test_merge_message.py PROSE pins.
- REPO.md Review checklist: I applied Every diff and Engine prompts. Scripts, Bot, and Hook do not apply.
- LESSONS.md: the CHANGELOG entry applies and was checked; no other entry matches the changed paths.
- No LSP use: the change is prose only.
