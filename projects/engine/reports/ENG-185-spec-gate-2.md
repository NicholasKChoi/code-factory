# ENG-185 spec gate (2)

Base origin/main (a15e37b). ticket-lint: no errors, no warnings.

## Notes

- Scope says to read the `branch` cell "via `graph.sh list`", but `pr.sh` does not call `graph.sh`. It parses TASK-GRAPH.md itself in the `pr_title` python block. Either way works; the implementer should extend that parse or call `graph.sh`, whichever is smaller.
- ENG-184 also edits `scripts/pr.sh` (new `base` subcommand and header). The edits touch different regions, so this is a merge-conflict risk, not throwaway work.
- Checked and fine: `pr.sh create` exists and calls `gh` with no graph check. tech-lead step 4 (line 126) and manage.md Batch gate line 1436 exist. The `docs/guide.md` `PR` row exists. The `PrCase.graph` helper gives every row branch `b`, and the existing `create` tests use base `main`, so they are unaffected. No other test calls `create`. The Scope rule for existing tests covers any later change.
- Risk `standard` is right. Items 3, 4, 5, 6, 7, 8, 9, 11, 12, 14 and 15 hold. Items 16 and 17 do not apply.

## Spec gaps

- Scope (`scripts/pr.sh` create) and Acceptance criterion 1 - the exact stderr sentence has no source in the design, CONTEXT.md, PROJECT.md Decisions, or an owner answer, so the author chose it. The implementer must copy it verbatim, and a test would pin the wording. Fix: state the required content instead. The stderr message names the refused base and says a standalone PR bases on the base branch. Criterion 1 asserts the message contains the base name, and no more wording than that. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
