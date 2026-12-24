# ENG-310 ticket 7 (re-spec 2)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-310-migration-021-prune.md`

## Summary

ENG-310, "Migration 021 prunes stale `.sh` allow rules; `allow --prune`" (component migrations, M7, Feature, standard risk, about 110 LOC, depends on ENG-309, ENG-267, ENG-268, ENG-297). I re-specced it from the Spec gaps and blocking findings in `reports/ENG-310-review-6.md`. Both gaps were tagged `[mechanical]`, so I applied each stated fix and then searched the ticket for the same pattern.

- **Criterion 4.** It now asserts that the file under another plugin path stays byte-identical. It no longer says the file "is not selected".
- **Criterion 5.** The selection mutation is now the two-part mutation the implementer used: select files by a rule under any plugin path, and also prune under any directory.
- **Criterion 6.** This is the permission-bit pre-write case. It skips under root, with the condition stated, as ENG-268 does.
- **New criterion 7.** This is the root-safe case, a write that fails past the check. It expects stderr passed through, exit 3, and one quoted `normal-shell:` line for the failing file and one for each later pending file.
- **Pattern-search fixes.** The search turned up three related spots:
  - Scope item 2 left out the failing-write path that the branch code copies from 020. It now states it.
  - Scope item 4 now states the root-skip rule, and that tests assert file contents rather than which file was selected.
  - The Unverified assumption on read-only paths said a parent that is a file could be used. That setup cannot apply to an existing file, so I corrected it.

The five blocking test findings are an unticked Required-fixes checklist under the third bullet of `## Re-spec 2 - 2026-12-23`. That bullet also records that the branch work at `342fc48b` stands.

Diagrams: the existing component flowchart is unchanged.
Open questions: none.
Overlap with other tickets: none found.

## Lint

`ticket-lint.py --graph ... --spec /home/choin/git/code-factory origin/main`: exit 0 and no errors. One warning stands: `review-only` on the docstring criterion, which is from respec 1. That criterion checks docstring prose, which no test can run, and it also names `test_load_budget.py` and `test_allow_coverage.py`. The rule allows a review-checked form for text no test can run.

Self-check of spec-gate items 1-17: skipped, because the ticket is `standard` risk and spec-gate runs it.

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-310-migration-021-prune.md
risk: standard
questions: 0
