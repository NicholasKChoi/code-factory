# ENG-091 ticket 9 (re-spec 3)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-091-squash-commit-type-badge-and-body.md
Lint: `ticket-lint.py` rc 0, no errors.

## Summary

"Squash and merge commits carry a type badge and a context body". This is a Chore in `commands`, prose only, sized at about 55 LOC (up from 40). It has no dependencies, Risk standard, Milestone none. Re-spec 3 folds in review 8:

1. **tech-lead step 5 failed-PATCH sentence**: the ticket now requires the reviewer's exact text: "When step 3's rewrite PATCH fails, the stale-body file it saves holds the body only; the title needs no separate save." Scope says stale-body saving applies only to step 3's rewrite on a non-fast-forward stop, never to a normal-path or new-task PATCH. A new criterion checks this.
2. **Spec gap decided (option a, widen `merge-failed`, no new class)**:
   - The manager prepares the commit message before `gh pr ready`: it reads the title, names the body file with `next.sh report pr-<n> merge-body`, and writes the file.
   - If any of these steps fails (title read non-zero or empty, `next.sh` non-zero or no path, Write fails), the manager runs neither `gh pr ready` nor `gh pr merge`, does not retry this call, and logs `merge-failed` with a detail naming the failed step.
   - The PR keeps its current state (a draft stays a draft). PRs above it in the stack fail `stack`.
   - It never merges without `--subject` and `--body-file`, so criterion 4 holds.
   - The body file is also removed when it was written but no merge ran.
   - Why this option: option (c) breaks criterion 4 and the owner's no-` (#<n>)` decision. Option (b) adds a class for one rare case. Running the preparation before `ready` keeps the Failed merge sentence true: a PR whose merge failed already ran `gh pr ready`.

The `commands/manage.md` lines that must change are listed in Scope:
- the Decline line class preamble ("for a merge that ran after every condition held and failed");
- the `merge-failed` class bullet;
- the Auto-merge sentence that a failed-merge PR already ran `gh pr ready`;
- the callers' "or whose merge fails" / "or its merge fails" wording (Batch gate step 5, babysit GREEN, and the open-PR pass if its wording names merge failure);
- on the branch, the "rules are unchanged" sentence and the `no merge body file` clause.

What stays the same: `merge-failed` keeps its last place in the class order, its never-open status, and the repeat rule. Failed merge keeps its meaning. Out of scope and criterion 5 now allow only this widening.

Criteria changed: 5 and 9 (body file before ready, removed when no merge ran). Criteria added: the preparation-failure scenario (prose-only, two cases) and the tech-lead stale-body scope. The base prose has no preparation step, so the scenario criterion only asks the implementer to quote the changed prose for both cases.

## Branch work

Tip 3c189a9 still stands for the title, the PATCH title, the subject and body-file flags, the body derivation, the file naming, the CHANGELOG entry, and the grep consistency. These parts need rework:
- the tech-lead step 5 failure sentence;
- the Auto-merge `next.sh`-failure clause and the "rules are unchanged" sentence;
- the Decline line `merge-failed` definitions;
- the ready-state sentence;
- the callers' wording;
- the CHANGELOG entry, if it describes the failure path.

## Diagrams

None (prose change, no new control loop).

## Open questions

None. The reviewer said no owner question is needed. The choice is consistent with existing rules, so I did not mark it `owner`.

## Overlap

None found. A grep of the branch's `commands`, `agents`, `scripts`, `pipelines`, `references`, `templates`, and `README.md` found `merge-failed` only in `commands/manage.md`.
