# ENG-224 spec-gate (round 2)

Read at `origin/main`. ENG-222 and ENG-223 were judged from their tickets. `ticket-lint.py` printed no errors. It printed 11 `sibling-overlap` warnings and 1 `review-only` warning.

## Notes

- `sibling-overlap` warnings:
  - `commands/manage.md` and `docs/guide.md` are `hubFiles`, so the rebase resolves their overlaps.
  - ENG-225, ENG-226, ENG-227, ENG-230 and ENG-231 touch no shared lines with this ticket. ENG-227 does not edit `templates/QUESTIONS.md` content. The `README.md` hit is moot: the ticket leaves `README.md` unchanged.
  - ENG-228 shares the Handoffs paragraph of `manage.md`. The ticket handles it: one statement, and the design-handoff sentence is left alone.
  - Parallel running is fine.
- The `review-only` warning is on criterion 2 (line 49 of the ticket). Criteria 2 to 10 are on prompt, doc and template text no test can run, so reviewer-confirmed is allowed. The one runnable criterion is the first, the allow-coverage test. It is a real check: `tests/acceptance/test_allow_coverage.py` scans `commands`, `agents`, `pipelines` and `references`, and flags a prefixed or wrong-interpreter call.
- Debugger preview link: the RCA template field `Debug branch` holds `debug/<id>` and its preview URL together. "Exactly as recorded" should be read as the URL token of that field. Only an `https://` token goes in `links=`.
- Existing tests: none pins the wording of `templates/QUESTIONS.md`, `agents/research.md`, `agents/debugger.md`, `pipelines/debug.md` or `commands/manage.md`.
  - `bot/tests/test_board.py`, `test_discord.py` and `test_sync.py` read the template's item-shape block only. That is ENG-223's `links:` line, and the line is added to both sides of their comparison.
  - The "Answerable as is" rewrite touches no test.
- Stale-doc search:
  - `agents/research.md` lines 61-72 are the only statement of hand-built permalinks and the state-dir exclusion. They are in Scope.
  - `templates/QUESTIONS.md` line 42 (the 1900 characters sentence) is in Scope.
  - `scripts/control.py`'s 1900 cap is an unrelated reply limit.
  - The four `docs/guide.md` sites (lines ~147, ~160, ~302, ~333) are all in Scope.
- Risk `standard` is right. No `criticalPaths` symbol is touched, and the change is prose only.
- Item 17 (rule exceptions): the ticket adds none. "A pure command handoff carries none" restricts and does not except.

## Spec gaps

- Scope (`commands/manage.md` Filing, `agents/research.md` Board item, `agents/debugger.md` Owner steps) - every `link.py state "$FACTORY_DIR" <path>` call says only "the report path", "the RCA path", or "the ticket, design, or prior report". ENG-222's `state` takes a path relative to the state dir (`FACTORY_DIR`) or an absolute path under it. But `research=` and the drafted item's report path are relative to `PROJECT_DIR` (`reports/<file>.md`). Passed as written, the path resolves against `FACTORY_DIR`. It is then absent, `link.py` exits 3, and the link is silently never produced, with no test or reviewer signal. An implementer would guess either form. Proposed fix: in each of the three files, and in the Links rule's call form in `templates/QUESTIONS.md`, state that the path argument is absolute (`$PROJECT_DIR/reports/<file>.md`, `$PROJECT_DIR/tickets/<id>.md`, the RCA's absolute path) or relative to `$FACTORY_DIR` (`projects/<slug>/...`), never the `PROJECT_DIR`-relative form `research=` uses. [mechanical]
- Acceptance criteria 2 vs Scope `commands/manage.md` Filing and criterion 4 - criterion 2 says "no other file restates the limits or the exit actions", but Filing and criterion 4 require "dropped when the item already has 5" and "at most 5", which restates the 5-link limit outside the template. An implementer cannot satisfy both. Proposed fix: reword the Filing step and criterion 4 so the merge drops the report link when the item is already at the Links rule's limit, pointing at the rule and not naming 5. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=2
