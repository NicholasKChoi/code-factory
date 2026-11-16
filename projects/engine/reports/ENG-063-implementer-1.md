# ENG-063 implementer report 1

- Ticket: ENG-063 (Bug, prose-only)
- Branch: eng-063-simplify-skips-branch-below-update-task
- Tip: 0a90b37bd891e15b17582de2bfd04397115d687f
- Base: origin/main a3b938eb08a3a9d01f4650c346bf811dd73ae860
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-063-simplify-skips-branch-below-update-task (fresh checkout; no own-commit check needed)

## Files touched

- commands/manage.md: Batch gate step 2 adds the skip rule for members with an update task above them and drops the "rebase rewrites an update task's branch, step 4 stops on exit 4" sentence. Step 4's exit 4 parenthetical no longer names simplify as a cause.
- CHANGELOG.md: Unreleased entry.

agents/tech-lead.md was not changed. Step 3's "a plain push suffices only because the manager syncs ..." covers origin moves (a rebase cascade or babysitter fix) and the sync before launch. It never assumed simplify rewrites update branches, so it stays true.

## Prose-only Bug record (scenario: L update below U update, origin unchanged, L has a trimmable change)

Base prose, `commands/manage.md` at a3b938e, Batch gate step 2:

> run `/simplify` in each task checkout in order (...), commit the trim to that task branch, then rebase the next branch up onto the new tip before moving on, ...
> When the lower branch's tip moved, that rebase rewrites the upper branch's commits while `origin/<upper>` stays put, so for an update task step 4's re-check of it stops on the replay guard (exit 4).

Under the base prose, simplify trims L, commits, and rebases U onto L's new tip. That rewrites U. Step 4 then exits 4 for U. If that stop were released, tech-lead's no-force push of U would be rejected after L was already pushed.

Changed prose (step 2):

> The brief names each batch member that has an update task above it in the batch, directly or through other members (step 1 decides update): simplify does not run `/simplify` in it, so its tip does not move and nothing is rebased onto it, and simplify's report lists each such branch as a skipped trim. Every other member follows the rest of this step, including an update task with no member above it or only new tasks above it. So the rebase rewrites only new tasks' branches: an update task's lower batch members are all skipped, and its own trim is a commit on its tip, which still descends from `origin/<branch>`, so tech-lead's plain push of it is a fast-forward while origin stays put.

Trace under the changed prose:
- Step 1 sync leaves both tips descending from their origin heads, and both are marked update.
- Step 2: the brief names L (U is above it), so L is not trimmed and its tip is unchanged. U has nothing above it, so it is simplified. Its trim is a commit on U's tip, and U is not rebased because L did not move.
- Step 3 runs the suite on U's tip.
- Step 4 re-checks L and U with `checkout.sh task`. L's tip is the tip the suite ran on, and so is U's (the suite ran after the trim). No `updated` line appears, so there is no move and no exit 4, because nothing was rewritten.
- Tech-lead step 3 pushes L, which is unchanged against its origin head. It then pushes U, which is its origin head plus a trim commit, a fast-forward. Nothing simplify did leads to a non-fast-forward rejection.

Other cases:
- A stack of only new tasks: no member has an update above it, so all of them are simplified and rebased as before.
- An update task as the topmost member: it is simplified, and members below it are skipped.
- A base-only branch: the existing sentence "A base-only branch is not in the brief" is unchanged.

Changed step 4 parenthetical:

> (exit 4 included: a branch rewritten locally while `origin/<branch>` stayed put stops here on the replay guard, whose message says this call's fetch did not move origin and names a local rewrite as a cause; simplify's step 2 rebase rewrites no update task's branch)

The base was: "(a branch simplify rewrote in step 2 while `origin/<branch>` stayed put stops here with exit 4, an expected guard stop ...)". A non-zero exit is still listed as a human-stop. No ENG-060 re-check prose (synced origin head, `ls-remote`) was added.

## Doc claims

- "simplify's report lists each such branch as a skipped trim": an instruction in the brief, which this prose itself defines.
- "So the rebase rewrites only new tasks' branches": the rebase runs only onto a simplified lower branch. A simplified member has no update task above it, or it would have been skipped, so the upper branch being rebased is not an update task.
- "its own trim is a commit on its tip, which still descends from `origin/<branch>`": an update task is never rebased by simplify (previous claim), and step 2 says "commit the trim to that task branch".
- "tech-lead's plain push of it is a fast-forward while origin stays put": agents/tech-lead.md step 3 (plain push via push.sh, never force). This holds only while origin has not moved; any other move is still covered by the step 4 move rules and the non-fast-forward human-stop.
- Step 4: "a branch rewritten locally while `origin/<branch>` stayed put stops here on the replay guard, whose message says this call's fetch did not move origin and names a local rewrite as a cause": restated from the step 1 prose (manage.md lines ~960-966) and the base text.
- CHANGELOG entry: restates the above. "Step 4 still stops on exit 4 for a branch rewritten locally while origin stayed put" is the step 4 parenthetical.

## Grep for stale statements

I grepped `commands/ agents/ pipelines/ references/ README.md docs/` for simplify, replay guard, and exit 4. The only statement that had become untrue was step 2 and step 4 in manage.md, and both are fixed.
- README.md:49 ("simplify trims each batch before suite") is batch-level. It was already loose before this change because of the low-risk skip, and it is still true at batch level, so I left it.
- docs/guide.md:106, 164, and 181 only name the simplify stage and its low-risk skip, so they are still true.
- agents/tech-lead.md:107-111 is still true (see above).

## Tests, mutation checks

- This is prose only, so there are no unit tests and no mutation checks. There is also no regress scratch checkout, as the ticket's prose-only rule says.
- `commands.lint`: I ran bash -n on all scripts and py_compile, and both passed. I did not run shellcheck because no script changed.
- `commands.unit`: 74 tests, OK (21 skipped, because discord.py is absent).
- build and codegen are not set.

## Invariant check

- Rules agree across agents: step 2, step 4, tech-lead step 3, and the CHANGELOG agree, and no file still says simplify rewrites an update branch.
- Merging stays gated: no push, PR, or merge step was added. Tech-lead's no-force push and its non-fast-forward human-stop are unchanged.

## Unverified assumptions added

None.

## Out-of-scope findings

- manage.md step 2 says "with the verbatim report line above", but no report line appears above it in step 2. The reference looks stale; I did not touch it.

## Status

needs_review
