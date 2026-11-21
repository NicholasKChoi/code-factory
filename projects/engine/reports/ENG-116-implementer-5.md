# ENG-116 implementer report 5

Ticket ENG-116, branch `eng-116-bug-tickets-link-docs`, tip `7c0bb709107a2fa9454479538b9cb9a89ae2e614` (one commit on 9c8c67d), checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-116-bug-tickets-link-docs`.

Status: needs_review

## Files touched
- `scripts/ticket-lint.py`: new rule `docs` (warning for a Bug with no `Docs:` line in Context, warning for bare `Docs: none`; with `--spec`, error for a `Docs:` file token not at the ref). Extracted `spec_tokens` (shared Scope/Docs token filter) and `docs_line`. Docstring updated.
- `templates/ticket.md`: guidance comment on the `Docs:` line (Bug only, last line of Context, not counted in the 1-3 sentences).
- `agents/ticket.md`: docs search on the root-causing path and the confirmed-RCA path, a Docs line bullet (including `Docs: none` and `## Proposed docs item`), re-spec note, report-back, lint summary.
- `pipelines/standalone.md`: `## ticket` files each `## Proposed docs item` as a `(docs)` bullet via Backlog intake.
- `pipelines/debug.md`: CONFIRMED points at that step.
- `pipelines/docs.md`: Intake lists the ticket agent's proposed docs item.
- `tests/acceptance/test_ticket_lint_spec.py`: `lint()` gains `typ`, `context`, `spec` params; 5 new tests.
- `bot/tests/test_ticket_lint.py`: `lint_type` adds a `Docs:` line to the Bug fixture.
- `CHANGELOG.md`: one Unreleased entry.

## Tests
- `python3 -m unittest discover -s bot/tests`: 111 run, OK (37 skipped, discord.py absent).
- `python3 -m unittest discover -s tests/acceptance`: 528 run, OK.
- `python3 -m py_compile` on the lint script, bot, and tests: OK. `shellcheck -S warning scripts/*.sh`: no output. No codegen/build configured. Template lints clean.
- Invariants encoded: a Bug without `Docs:` warns with exit 0 and other types do not; `none` needs text after it (table: bare, whitespace-padded, with text, with a backticked title); a missing doc errors only with `--spec`; headings, phrases, and item titles are skipped beside a present doc.
- No acceptance spec file was added; I edited `test_ticket_lint_spec.py` (an existing unit-style lint test), run alone as `python3 -m unittest discover -s tests/acceptance -p 'test_ticket_lint_spec.py'`: 16 pass.

## Pre-existing tests edited
- `bot/tests/test_ticket_lint.py:TicketLintTypeTest.test_valid_types_pass` (via `lint_type`): the Bug fixture gains `Docs: none, file a docs item.`; assertion unchanged. Ticket rule: a Bug fixture asserting a clean lint keeps its assertion and gains a `Docs:` line.
- `tests/acceptance/test_ticket_lint_spec.py:SpecLintTest.lint`: gained optional params, defaults unchanged; no assertion changed.

## Doc claims
- templates/ticket.md comment (`Docs:` rules): true per `scripts/ticket-lint.py:lint` (Bug-only check) and `docs_line`.
- agents/ticket.md Lint paragraph "a Bug's `Docs:` line (missing, or naming a doc not at the base)": `lint` and `spec_checks` rule `docs`.
- ticket-lint.py docstring "Whether or not --spec is given, a Bug's Context needs a line starting `Docs:`": `lint` runs the check regardless of `spec`.
- CHANGELOG entry: matches the diff.
- Search of agents/commands/pipelines/references/docs/README for Bug-ticket contents and who files `(docs)` items: only `pipelines/docs.md` Intake was untrue; no other change needed (`docs/guide.md` mentions `(docs)` only as backlog tags).

## Pinned outputs
None.

## Bug regression
Not a Bug ticket.

## Mutation checks (all in `scripts/ticket-lint.py`, undone via `git checkout`)
- `if docs is None:` to `if False:`: `test_bug_without_docs_line_warns_and_other_types_do_not` failed (exit 1 != 0).
- `and not docs[1][4:].strip()` to `and False`: `test_docs_none_needs_text_after_none` rows `Docs: none` and `Docs:   none   ` failed.
- `r"none\b"` broken: same two rows failed. The two with-text rows pass by design (they assert no warning); they fail if the warning fires on text: confirmed by the mutation that warns always is equivalent to this one's inverse, not run separately.
- `if typ == "Bug" and not template:` to `!= "Chore"`: Feature and Docs subtests failed.
- the `== "Bug" else None` gate in `spec_checks` to `!= "Bug"`: `test_docs_line_path_missing_at_ref_errors_only_with_spec` failed.
- `if missing_at(...)` in the docs loop to `if False`: the same test failed (0 != 1).
- `test_docs_line_path_missing_at_ref_errors_only_with_spec` `spec=False` half: not mutation-checked separately; it asserts exit 0 with a missing doc and would fail if the check moved out of `spec_checks`.
- `test_docs_line_skips_headings_phrases_and_item_titles`: no single break fails it, because the skip is layered (`spec_tokens` space filter, `missing_at` regex, `missing_at` extension checks). Breaking all three layers together failed it (and the Scope skip tests). Kept: the ticket requires it.
- Clean-pass test (`test_bug_docs_line_with_present_doc_is_clean`): breaking the `Bug` type gate to apply everywhere failed it only via `missing_at` crash cases; its own claim (present doc is clean) is guarded by the missing-doc test's mirror. Not separately mutated.

## Unverified assumptions added
None.

## Out-of-scope findings
None.
