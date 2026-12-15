# ENG-232 spec-gate 4

Base checked: origin/main (7154c9a). Lint exits 0 with warnings only.

## Notes

- Grounding holds. `commands/manage.md` is 175156 bytes at origin/main. `MANAGE_LIMIT` is 175146 in `tests/acceptance/test_load_budget.py`. `test_manage_md_is_within_its_limit` reads the file and fails at the base. No other test reads manage.md.
- Open PRs that touch manage.md today are #314 (ENG-228) and #316 (ENG-225). #313, #315 and #317 do not. This matches the ticket's Context. The headroom rule sizes the trim from whatever is open when the implementer starts.
- ENG-224 is not yet an open PR. If it grows manage.md after the implementer measures, it will need its own trim. That is expected under "a later change that shrinks the file lowers it".
- Lint sibling-overlap warnings, judged: ENG-223, 224, 225 and 228 name `commands/manage.md` or `README.md`. The overlap is intentional. The ticket removes text, and the other PRs rebase onto it. Textual conflicts are possible where a PR edits a paragraph the trim shortens. The implementer should avoid the paragraphs the open PRs' diffs touch. The ticket says the PRs pick up the trim by rebasing.
- Lint review-only warning on criterion 4: manage.md is a prompt no test can run, so the reviewer-confirmed form is allowed.
- Scope says "the one site found at the base" for references to manage.md. That undercounts: agents, commands, pipelines and docs/guide.md name many manage.md sections. It is harmless, because Scope keeps every `##` and `###` heading and criterion 5 covers dangling references. A reworded "keep every heading" would be tidier.
- Risk `standard` fits: prose only, no `criticalPaths` symbol, no `strongModelTriggers`. Decisions, On merge (`none`), Unverified assumptions (`none`), Diagrams and Input validation raise no gap. The BACKLOG docs item is a separate ticket, not duplicated work.

## Verdict
verdict: READY
