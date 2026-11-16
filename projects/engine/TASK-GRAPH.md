# code-factory engine: Task graph

Structured rows only. Narrative lives in the ticket file.

Statuses: `draft` → `spec_ready` → `ready` → `in_progress` → `needs_review` → `reviewed` → `tested`
→ `in_review` → `awaiting_merge` → `integrated`. Side states: `needs_spec`, `rework`, `bounced`,
`blocked`, `superseded`, `discarded`.

| id | title | milestone | criteria | component | risk | dependsOn | relatesTo | branch | branchTip | status | reworkCount | pr | ticket |
|----|-------|-----------|----------|-----------|------|-----------|-----------|--------|-----------|--------|-------------|----|--------|
| ENG-001 | Acceptance harness fixture with init-state and locate cases | M1 | M1.1,M1.2 | scripts | standard | | | eng-001-acceptance-harness-fixture | 57840cb6498b852970325e25103357529acea6e6 | integrated | 1 | 30 | tickets/ENG-001-acceptance-harness-fixture.md |
| ENG-002 | Acceptance cases for lock, graph, and discovery | M1 | M1.2 | scripts | standard | ENG-001 | | eng-002-acceptance-cases-lock-graph-discovery | 66c79ea6291d5ae0c97c3c55f7aef8222a24ef29 | integrated | 2 | 34 | tickets/ENG-002-acceptance-cases-lock-graph-discovery.md |
| ENG-003 | checkout.sh task, fetch, remove, and the clone model | M1 | M1.3,M1.2 | scripts | high | ENG-001 | | eng-003-checkout-sh-task-fetch-remove | 5146be5fa7e3fda6cd5cecdd67e74c7212fb1075 | integrated | 3 | 33 | tickets/ENG-003-checkout-sh-task-fetch-remove.md |
| ENG-004 | checkout.sh scratch checkouts and clean | M1 | M1.4,M1.2 | scripts | high | ENG-003 | | eng-004-checkout-sh-scratch-and-clean | d2a294f | integrated | | 36 | tickets/ENG-004-checkout-sh-scratch-and-clean.md |
| ENG-005 | Migration 005: convert task worktrees to clones | M1 | M1.5,M1.2 | scripts | high | ENG-003 | | eng-005-migration-005-task-clones | 714628c | integrated | 1 | 37 | tickets/ENG-005-migration-005-task-clones.md |
| ENG-006 | Rewrite every checkout statement in agents, commands, pipelines, references, docs | M1 | M1.4,M1.3 | agents | high | ENG-003,ENG-004,ENG-005 | | eng-006-rewrite-checkout-statements | 65ccaa3 | integrated | 1 | 38 | tickets/ENG-006-rewrite-checkout-statements.md |
| ENG-008 | Document /code-factory:managers and the footer hook | none | none | hook | low | ENG-007 | | eng-008-document-managers-and-footer-hook | b26a5fbeea2a41d65f419bc5cd3dece8e2c3ef00 | integrated | | 35 | tickets/ENG-008-document-managers-and-footer-hook.md |
| ENG-007 | ticket-lint accepts Type Docs | none | none | scripts | low | | | eng-007-ticket-lint-accept-docs-type | cd8b8a4b63a5fe6dcb6cafca81ae00626f2042c2 | integrated | | 31 | tickets/ENG-007-ticket-lint-accept-docs-type.md |
| ENG-009 | Drive log totals the per-pass cost | none | none | scripts | standard | | | eng-009-drive-log-cost-totals | b0d189baaab12f6642e77a77f0b2f4ccee28a6c2 | integrated | 1 | 32 | tickets/ENG-009-drive-log-cost-totals.md |
| ENG-010 | Add shellcheck to lint | none | none | | standard | | | eng-010-shellcheck-in-lint | e5e6c023ff534eac909d377cfea1836a15462130 | integrated | | 52 | tickets/ENG-010-shellcheck-in-lint.md |
| ENG-011 | Name who pushes rework to an open PR | none | none | | high | | | eng-011-rework-push-owner | bb94e043e6ef7f9156282c1f0fde46766b5e1c4c | integrated | 1 | 53 | tickets/ENG-011-rework-push-owner.md |
| ENG-012 | Babysitter stages without git add -A | none | none | | low | | | eng-012-babysitter-no-git-add-all | | integrated | | 51 | tickets/ENG-012-babysitter-no-git-add-all.md |
| ENG-013 | Drive loop renewer releases stdout and stderr | none | none | scripts | low | | | eng-013-drive-loop-renewer-releases-stdio | d0aeaf7 | integrated | 1 | 54 | tickets/ENG-013-drive-loop-renewer-releases-stdio.md |
| ENG-014 | Test that only standalone can be due early | none | none | scripts | low | | | eng-014-discovery-early-due-standalone-only | 2096f53 | integrated | | 55 | tickets/ENG-014-discovery-early-due-standalone-only.md |
| ENG-015 | Document remove inside-checkout exit in design M1 | none | none | scripts | low | | | | | integrated | | | tickets/ENG-015-design-m1-remove-inside-checkout.md |
| ENG-016 | checkout.sh prefixes every git error | none | none | scripts | low | | | eng-016-checkout-sh-prefix-git-errors | 6c43d70 | integrated | 1 | 61 | tickets/ENG-016-checkout-sh-prefix-git-errors.md |
| ENG-017 | graph.sh list without columns | none | none | scripts | low | | | eng-017-graph-list-without-columns | 6f8f3f7 | integrated | | 60 | tickets/ENG-017-graph-list-without-columns.md |
| ENG-020 | Name the gh api PATCH fallback for PR edits | none | none | agents | low | | | eng-020-pr-edit-api-fallback | 01d0d21 | integrated | | 59 | tickets/ENG-020-pr-edit-api-fallback.md |
| ENG-021 | Push with an HTTPS fallback | none | none | scripts | standard | | | eng-021-push-over-https-fallback | ba88db8 | integrated | 1 | 62 | tickets/ENG-021-push-over-https-fallback.md |
| ENG-022 | common.md: PROJECT_DIR optional for discovery | none | none | pipelines | low | | | eng-022-common-project-dir-exception | de3743a | integrated | | 58 | tickets/ENG-022-common-project-dir-exception.md |
| ENG-023 | Wrap long lines in init and manage | none | none | commands | low | | | eng-023-wrap-long-lines-init-manage | 5c905e9 | integrated | | 56 | tickets/ENG-023-wrap-long-lines-init-manage.md |
| ENG-026 | gitattributes union merge for CHANGELOG | none | none | scripts | low | | | eng-026-gitattributes-changelog-union | 57ff39b | integrated | | 57 | tickets/ENG-026-gitattributes-changelog-union.md |
| ENG-024 | Add the fail-closed rule for destructive-step guards to the Scripts checklist and LESSONS | none | none | | low | | | | | discarded | | | tickets/ENG-024-destructive-step-fail-closed-rule.md |
| ENG-025 | Extend the REPO.md engine-prompts trace item to inputs a launch does not provide | none | none | | low | | | | | discarded | | | tickets/ENG-025-repo-md-trace-launch-inputs.md |
| ENG-027 | Close source GitHub issue when the fix merges | none | none | | standard | | | eng-027-close-source-issue-on-merge | 8415a7133f16aa8228a0b47992281f9259d95883 | integrated | | 65 | tickets/ENG-027-close-source-issue-on-merge.md |
| ENG-028 | init warns when autoMerge requires checks and no CI exists | none | none | | low | | | eng-028-init-warn-automerge-no-ci | 60cc47a | integrated | | 63 | tickets/ENG-028-init-warn-automerge-no-ci.md |
| ENG-029 | Name the suite unit log location in agents/suite.md | none | none | | low | | | eng-029-suite-log-location | 44889efd2cd69aa47380e92798a4f19b8e6193a3 | integrated | | 69 | tickets/ENG-029-suite-log-location.md |
| ENG-030 | Run backlog triage in every drive pass | none | none | | standard | | | eng-030-drive-triage-every-pass | 0d207b47cb53c1da7b6c3c25ec69baae451f8ded | integrated | | 70 | tickets/ENG-030-drive-triage-skipped.md |
| ENG-031 | Batch reworked stacked tasks under an open PR | none | none | | high | | | eng-031-stacked-rework-batching | af3ca8aee47fefdad6d4db4f532edc27b31f91ea | integrated | | 79 | tickets/ENG-031-stacked-rework-batching.md |
| ENG-032 | Prune merged PRs from checkpoint openPRs | none | none | | standard | | | eng-032-prune-merged-openprs | a1f905e0c218bbe3ef9f5279315814d403e1a46e | integrated | 1 | 78 | tickets/ENG-032-prune-merged-openprs.md |
| ENG-033 | Return tested task with unchanged head to in_review | none | none | | high | ENG-031 | | eng-033-tested-same-head-in-review | fe7bf8eb538e3308f1a40cbc49ee1509e9f66781 | integrated | | 80 | tickets/ENG-033-tested-same-head-in-review.md |
| ENG-034 | Rewrite update PR bodies after a non-fast-forward stop | none | none | | high | ENG-031,ENG-033 | | eng-034-update-pr-stale-risk | 6dc0d64303318ecabf76f132274eb75574e89c64 | integrated | | 81 | tickets/ENG-034-update-pr-stale-risk.md |
| ENG-035 | Close the issue when a sibling ticket is discarded | none | none | | standard | | | eng-035-close-issue-discarded-sibling | e2e96c3 | integrated | | 72 | tickets/ENG-035-close-issue-discarded-sibling.md |
| ENG-037 | Say what replaces the regression test for a prose-only Bug fix | none | none | | low | | | eng-037-prose-only-regression-substitute | 8f353d737a6131c22c0bc5d96dccb352e9992b7e | integrated | | 82 | tickets/ENG-037-bug-prose-only-regression-substitute.md |
| ENG-036 | checkout.sh task replays local commits onto a moved origin | none | none | scripts | high | | | eng-036-checkout-task-replay-local-commits | 2a035a78a084436ea73c712c38e0c2685e539ead | integrated | 1 | 88 | tickets/ENG-036-checkout-task-replay-local-commits-onto-moved-origin.md |
| ENG-039 | Stale-body file records the PR head; drive loop sees it change | none | none | commands | high | | | eng-039-stale-body-head-and-pass-change | f3e0d777da987d0edce1eeda2dc5d478283a763c | integrated | | 83 | tickets/ENG-039-stale-body-head-and-pass-change.md |
| ENG-040 | Fix the subject of the manage.md intake closing sentence | none | none | commands | low | | | eng-040-manage-intake-wording-subject | bf7050e9d356c2b5ed4b42606a1b00d25b486545 | integrated | | 84 | tickets/ENG-040-manage-intake-wording-subject.md |
| ENG-041 | Log the stale-body retry failure once per file | none | none | | standard | | | eng-041-stale-body-retry-failed-log-once | cdb41d03a30e73a12254c0901188e205193c489b | integrated | | 91 | tickets/ENG-041-stale-body-retry-failed-log-once.md |
| ENG-042 | Merge duplicate CHANGELOG Unreleased bullets | none | none | | low | | | eng-042-changelog-merge-duplicate-bullets | 5dfbb3e92950f7da11bbe24a6fde881109c02455 | integrated | | 89 | tickets/ENG-042-changelog-merge-duplicate-bullets.md |
| ENG-043 | Name the stackMarker source in tech-lead and rebase | none | none | | low | | | eng-043-stackmarker-source | 375ad21120c1734c136f87b979d9bdb2eebbbb7d | integrated | | 90 | tickets/ENG-043-stackmarker-source.md |
| ENG-044 | Cover stacked sync replay of lower rework copies | none | none | | standard | | | eng-044-stacked-sync-lower-rework-copies | e9a05385ede683752451d4bd391712b16ecb1f68 | integrated | 1 | 93 | tickets/ENG-044-stacked-sync-lower-rework-copies.md |
| ENG-045 | Own-commit check on agent task sync | none | none | | standard | | | eng-045-agent-task-sync-own-commit-check | 63a5156d8defccc1f33b04380829d29c33c12304 | integrated | | 92 | tickets/ENG-045-agent-task-sync-own-commit-check.md |
| ENG-046 | Replay guard message when origin did not move | none | none | | standard | | | eng-046-replay-guard-message-when-origin-did-not-move | 80726c9b7049a87a1248101b9bea941f607c5164 | integrated | | 94 | tickets/ENG-046-replay-guard-message-when-origin-did-not-move.md |
| ENG-047 | checkout.sh is-ancestor probes fail closed | none | none | | standard | | | eng-047-checkout-is-ancestor-fail-closed | 4f419ec15c1a335c29edf37442181869023926ab | integrated | 1 | 95 | tickets/ENG-047-checkout-is-ancestor-fail-closed.md |
