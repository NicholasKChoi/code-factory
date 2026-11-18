# ENG-095 spec gate (report 4)

Verdict: READY

Read at origin/main: commands/manage.md (`Mode: run` step 0, Auto-merge), scripts/merge-message.sh, scripts/allow.sh, tests/acceptance/test_merge_message.py, tests/acceptance/test_manage_next_calls.py, INVARIANTS.md.

## Prior gaps (report 2)

- Closed-PR hook: closed. The ticket is narrowed to merged PRs. A merge moves the base tip, so the batched `gh pr list` read in step 0 Merges covers it.
- Test placement: closed. The pin is its own table and test class keyed on `## Mode: \`run\`` through `manage_sections()`. `sections()` splits only at headings, and `Mode: run` has no inner heading before `## Mode: drive`, so the whole step list is one section.

## Checks

- Grounded scope: `Mode: run` step 0 Merges, the `clean` subcommand, the Auto-merge `clean` wording, and the `CLEAN`, `norm`, and `manage_sections` names all exist. `clean` removes only `pr-<n>-merge-body-<k>.md` and exits 0 when none exist. On failure it prints a line holding the path. `allow.sh` has `Bash(bash $scripts/merge-message.sh *)`, so the call needs no new rule.
- Existing tests: nothing in tests/ pins `Mode: run` or the Merges text. The `REQUIRED` table entries sit in other sections, and `PROSE` covers only Auto-merge. The "existing tests unaffected" claim holds.
- Invariants, risk (standard: no criticalPaths item or strong-model trigger), size, dependencies, On merge, Unverified assumptions (none is right), diagrams, input validation, and docs all pass. The ticket adds no `gh pr create`, `ready`, or `merge` step.
- Overlap: no open ticket in TASK-GRAPH touches Merges handling. ENG-092, ENG-093, and ENG-094 are unrelated.
- Auto-merge already cleaned a PR that reconcile later cleans again. This is harmless because `clean` is idempotent, and the ticket says so.

## Notes (non-blocking)

- The "before step 1 begins" check needs a marker in the section text. Top-level `1. spec-gate on` and the sub-step `1. **Tickets to rows**` both start with "1.". The implementer should anchor on the top-level `1. spec-gate on` item.
- The TASK-GRAPH row title ("merged PR's merge-body file") is fine and matches the narrowed ticket.
