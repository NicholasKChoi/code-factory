# ENG-263: Document the manager prompt's full set of load-budget caps in the guide

- **Type**: Docs
- **Component**: commands
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 20 (prose in the Load budget section of `docs/guide.md`; no business logic)
- **Depends on**: ENG-261
- **On merge**: none
- **Source**: BACKLOG.md (docs) item "docs/guide.md Load budget section covers only MANAGE_LIMIT" (discovery docs 2026-12-21)

## Context

`docs/guide.md` "Load budget" says `tests/acceptance/test_load_budget.py` caps only `commands/manage.md` at `MANAGE_LIMIT`. The test now also caps each file under `references/manage/` (`REFERENCE_LIMITS`), the whole manager prompt (`TOTAL_LIMIT`), and the heaviest pass's load (`DRIVE_PASS`, `DRIVE_PASS_LIMIT`), so a reader following the guide would miss three of the four caps.

## Scope

Docs only; no code or test changes. Edit the `### Load budget` section of `docs/guide.md`. Claims to fix or add, each checked against `tests/acceptance/test_load_budget.py`:

1. The opening claim that the test caps only `commands/manage.md` is untrue: it also caps each file under `references/manage/` (`REFERENCE_LIMITS`, one entry per file, a new reference file needs an entry), the sum of `commands/manage.md` and every reference file (`TOTAL_LIMIT`, so moving text between files must not grow the whole), and the sum of `commands/manage.md` and the files in `DRIVE_PASS` (`DRIVE_PASS_LIMIT`, the heaviest single pass).
2. "Every manager pass reads `commands/manage.md` in full" stays true; add that reference files are read on demand (`commands/manage.md` Reference files), which is why each has its own cap and the drive pass its own sum.
3. The paragraph on `MANAGE_LIMIT` ("a round figure above the file's size", "only a split or trim ticket changes the constant", "raising it is an owner decision") is stated for `MANAGE_LIMIT` alone; extend it to the per-file, total, and drive-pass caps as the test's header comment states (each cap sits about 10% above its file's size when set, lowered after a substantial shrink, raised only by an owner decision). State the rule, not today's figures.
4. The trimming paragraph ("trim redundancy only ...") names only `commands/manage.md`; make it apply to any capped file.
5. Search done for other sites: `git grep -n -i 'MANAGE_LIMIT\|load budget\|load_budget'` over `docs/`, `README.md`, `agents/`, `commands/`, `pipelines/`, `references/` finds only this section of `docs/guide.md`. Show no byte figures in the doc; they change whenever a cap is tuned.

**Out of scope:** the test file, its constants, `commands/manage.md`, and any reference file.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `docs/guide.md` Load budget states that `test_load_budget.py` caps `commands/manage.md`, each `references/manage/` file, the whole manager prompt, and the drive pass's load, naming `MANAGE_LIMIT`, `REFERENCE_LIMITS`, `TOTAL_LIMIT`, and `DRIVE_PASS_LIMIT` (review reads each against the test file).
- [ ] The section states that a new reference file needs its own entry, and that the rules for setting, lowering, and raising a cap apply to every cap (review reads against the test's header comment).
- [ ] The section quotes no byte count or cap value (review reads; the section carries no digits for sizes).
- [ ] No other doc under `docs/` or `README.md` states that only `commands/manage.md` is capped.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-12-21 (review, text)
Source: reports/ENG-263-review-4.md; passed tips: none; bounced tip: bb1619872b04cc0b5cd5cb6d64220627838222de

### Required fixes
- [x] docs/guide.md:491 - (text) Replace "Each cap is a round figure about 10% above its file's (or sum's) size when it was set, not the exact size, so ordinary edits fit under it." with exactly: "Each cap is a round figure above its file's or sum's size when it was set, not the exact size, so ordinary edits fit under it: about 10% above for a file cap, and less for `TOTAL_LIMIT` and `DRIVE_PASS_LIMIT`."
