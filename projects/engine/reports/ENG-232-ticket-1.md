# ENG-232 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-232-trim-manage-md-under-limit.md

Bug, standalone, component commands, Priority high, Risk standard, LOC 0 (prose-only net deletion, 300-600 bytes), no dependencies. Trims `commands/manage.md` to at least 300 bytes under `MANAGE_LIMIT` (headroom for the ~97-byte growth in the open PR), redundancy only, no rule/exception/pointer sentence deleted, `MANAGE_LIMIT` unchanged. Criteria: size test passes (fails at base, 175156 bytes), constant unchanged, diff only removes/shortens, no-rule-lost record quoted from base in the implementer report and read by review, no dangling section references. Prose-only: the fix is a prompt file; the existing `test_manage_md_is_within_its_limit` is the failing-at-base test.

Risk: standard. No strongModelTriggers hit (no behavior, loop, contract, or concurrency change); it only touches prose. Adjacent invariants named.

Diagrams: none required. Open questions: 0.

Lint warnings left standing: sibling-overlap with ENG-223/224/225/228 on `commands/manage.md` and `README.md`. manage.md is a `hubFiles` entry (conflicts mechanical, rebase agent resolves; ticket adds no dependsOn). The README mention is only a search target for stale references, not an edit. review-only warning on the no-rule-lost criterion: prose cannot be tested, so review reads it, as the prose-only rules allow.

Docs: none. Proposed docs item below.

## Proposed docs item

Title: `Document the manage.md load budget and how to trim under it`. Code: `tests/acceptance/test_load_budget.py:MANAGE_LIMIT` and `budget_failure`. Claim to add: `commands/manage.md` has a byte ceiling enforced by acceptance; a growing change must lower the file, and the constant is only lowered, never raised.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-232-trim-manage-md-under-limit.md
risk: standard
questions: 0
