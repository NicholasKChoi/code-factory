# ENG-056 ticket report 3 (re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-056-auto-merge-match-head-commit.md

## Summary

ENG-056 "Pin Auto-merge's `gh pr merge` to the head its checks evidence judged". Bug, component commands, Milestone none, Risk high, about 30 prose lines in commands/manage.md (Auto-merge, Batch gate step 5, babysit GREEN, open-PR pass step 3) plus a CHANGELOG entry. Now `Depends on: ENG-054`, which depends on ENG-053. Neither is integrated: ENG-053 is in needs_review, and ENG-054 is in needs_spec with no branch. The ticket therefore describes the prose as they leave it, and criterion 1's base is `origin/main` with ENG-053 and ENG-054 integrated. The 10 criteria cover these points:
- the prose-only head-moved scenario;
- the pin, defined once for each caller and each `requireChecks` value;
- ci-wait passing on a newer head, which fails closed;
- the pin after a rebase;
- the failed-merge rule;
- the failed-merge PR state;
- doc agreement, CHANGELOG, tests and lint, and invariants.

Gate-2 gaps resolved:
1. Depends on is now ENG-054. A new Context subsection describes the end state ENG-053 and ENG-054 leave: the keep-its-state rule, and the `not auto-merged:` form with its never-open rule, repeat rule, and Final summary listing.
2. The Logging bullet is replaced. A failed merge is a not-auto-merged outcome logged under ENG-054's Auto-merge rule. Its `<reason>` is the stderr first line, plus the head-moved wording when the diagnostic head differs from the pin. ENG-054's never-open rule applies, so the line does not block a later Auto-merge. ENG-054's repeat rule also applies unchanged: when the PR's latest decline line has the same reason, no new line is logged. The bullet says not to restate ENG-054's form or rules and not to reword open-PR pass step 5. Criterion 5 now checks these points and checks that the line form and the never-open and repeat rules are still each stated once.
3. The PR-state bullet now only adds the failed-merge case (ready for review, open, not re-drafted) beside ENG-053's keep-its-state rule, and leaves ENG-053's sentence unchanged. Criterion 6 now reads: "stays ready and open, not re-drafted, and no sentence implies it is draft".

Criteria 1, 5 and 6 are tagged `(respec 2)`, and a `## Re-spec 2 - 2026-11-16` section is appended. ticket-lint.py exits 0 with no output.

## Diagrams

None (single component, not a core control loop).

## Open questions

none

## Overlap

- ENG-053 and ENG-054: these are now dependencies. Out of scope names their wording and rules so ENG-056 does not restate them.
- ENG-055 (needs_review) edits open-PR pass gating and the Auto-merge caller list, not the merge command. It is a likely rebase neighbor in the same section, but its work does not overlap with this ticket. It is not a dependency.
