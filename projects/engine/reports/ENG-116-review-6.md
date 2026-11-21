# ENG-116 review 6

Branch `eng-116-bug-tickets-link-docs`, tip `7c0bb709107a2fa9454479538b9cb9a89ae2e614`, base `origin/main` (9c8c67d). Full review (not delta mode). Type Chore, Risk standard.

**Verdict: APPROVE**

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

1. Bug with no `Docs:` line warns, exit 0; with a present doc it is clean: **pass**. `scripts/ticket-lint.py:351-355`. Tests: `test_bug_without_docs_line_warns_and_other_types_do_not` (fails if the rule is absent, per the implementer's `if False` mutation) and `test_bug_docs_line_with_present_doc_is_clean` (`docs/guide.md` is committed in `setUp`).
2. (respec 1) `Docs: none` with only whitespace after it warns; any text after it does not: **pass**. `ticket-lint.py:356` (`docs_line` strips leading whitespace, and `[4:].strip()` checks the tail). The table `test_docs_none_needs_text_after_none` covers bare, padded, prose, and a backticked title. Each row can fail: rows 1-2 under the `and False` mutation, rows 3-4 if the tail check is dropped.
3. With `--spec`, a doc path missing at the ref is an error (exit 1), and without `--spec` it is not checked: **pass**. `ticket-lint.py:244-248`, which runs only from `spec_checks`. Test: `test_docs_line_path_missing_at_ref_errors_only_with_spec`.
4. (respec 1) Headings, phrases, and extension-less titles next to a present doc are clean: **pass**. The filter `spec_tokens` (shared with Scope) plus `missing_at` does the skipping. `test_docs_line_skips_headings_phrases_and_item_titles` fails on an implementation that checks every backticked token for existence directly, so it can fail for a real reason, even though no single-line mutation of the layered filter breaks it.
5. Feature, Chore, and Docs tickets without `Docs:` are not warned, and the template lints clean: **pass**. The subTests in test 1 cover the types. I ran `ticket-lint.py templates/ticket.md`: exit 0, no output. The existing `test_template_lints_clean` tests (both suites) still pass.
6. (respec 1) Template and agent prose cover both Bug paths, the last-line placement, `none` plus an item, and `## Proposed docs item`: **pass**. Root-causing bullet: `agents/ticket.md:58-61`. RCA bullet: `:67-68`. Docs line bullet: `:69-76`. Re-spec: `:213-214`. Report back: `:240`. Template comment: `templates/ticket.md:41-48`.
7. (respec 1) The filing step is in `pipelines/standalone.md`, debug CONFIRMED points at it, and docs Intake lists it; nothing states these untruly: **pass** (but see note 1). I grepped `agents/`, `commands/`, `pipelines/`, `references/`, `docs/guide.md`, and `README.md`. None of them states a Bug ticket's Context contents or a closed list of `(docs)` sources that the change makes untrue. `docs/guide.md:248,377` and `commands/manage.md:200,246,864` mention `(docs)` only as a tag.
8. (respec 1) py_compile passes, both suites pass, and pre-existing assertions are kept: **pass**. `commands.lint` exits 0 (I ran it; shellcheck present, no output). For the full suites I rely on the implementer's record: acceptance 528 OK, bot 111 OK. I ran the ticket-lint subsets myself: 23 acceptance tests and 4 bot tests, OK. Pre-existing tests: `bot/tests/test_ticket_lint.py` `lint_type` adds a `Docs:` line to the Bug fixture and keeps the assertion `(0, "")`, per the ticket's rule for existing tests. The `SpecLintTest.lint` helper gains optional params whose defaults keep the old behavior. No assertion changed.
9. No INVARIANTS.md regressions: **pass** (below).

Chore check: no pre-existing test assertion changed. See note 2 on whether the behavior change fits Chore.

## Invariants touched

- **Rules agree across agents** (`agents/**`, `pipelines/**`): **holds**. The `Docs:` rule reads the same in `agents/ticket.md` and `templates/ticket.md`. The `## Proposed docs item` heading is written by the ticket agent and read in `pipelines/standalone.md:27-30`. `pipelines/debug.md:29` points at that step, and `pipelines/docs.md:9-11` lists the source. Note 1 covers how the re-spec path reaches that step.
- **State upgrades are never skipped** (`templates/**`): **holds**. `templates/ticket.md` is a guidance comment in a template that agents read. No state file, REPO.md field, or layout changes, so no migration is needed.
- **Merging stays gated**: **holds**. No gh calls were added.
- **Plugin paths stay portable**: **holds**. No new plugin path references.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no browser UI.

## Non-blocking notes

1. **The re-spec path may not reach the filing step.** `pipelines/standalone.md:27` says its filing step covers "a re-spec". But a Bug re-spec is driven from `commands/manage.md` Re-spec (around lines 753-767), which never points at `pipelines/standalone.md` `## ticket`. A manager re-speccing a Bug in a drive pass would follow manage.md and could skip filing a newly reported `## Proposed docs item`. The ticket deliberately chose standalone as "the one statement" of the step, so the diff matches the spec. If this matters, a later ticket could add a one-line pointer in manage.md Re-spec.
2. **Type Chore vs behavior change.** The change adds a lint warning and a new source of BACKLOG items, which is tooling behavior the owner sees. The ticket says it was typed Chore on instruction (ticket report 1) and frames it as product-invisible tooling. The implementer wrote the tests the criteria require, so acceptance coverage is not lost. I am not bouncing on it; flagging it for the manager.
3. **Marker for the filed bullet is unstated.** `pipelines/standalone.md:28` files the bullet "per `manage.md` Backlog intake". Backlog intake gives agent-reported findings a `[follow-up <id>]` marker and gives discovery, retro, owner, and bot items none. It does not say which applies to a ticket agent's docs proposal. This is minor; either reading works with the `(docs)` tag.
4. **Docs grouped under `--spec` in the Lint paragraph.** `agents/ticket.md:233-234` lists "a Bug's `Docs:` line (missing, …)" among the `--spec` mechanical items of spec-gate's checklist. The missing-line warning actually runs with or without `--spec` (`ticket-lint.py:351`). The sentence is still true, because the check does run under `--spec`, but it groups the check slightly loosely.
5. **Bare `Docs:` with no value.** A `Docs:` line with no value at all is neither warned nor checked. The ticket does not ask for this; it could be a follow-up.
6. **Line length.** `agents/ticket.md:233` and `scripts/ticket-lint.py:34` are about 117 characters, while nearby lines wrap at about 100.

## Coverage

- Files reviewed: all 9 changed files (`CHANGELOG.md`, `agents/ticket.md`, `bot/tests/test_ticket_lint.py`, `pipelines/debug.md`, `pipelines/docs.md`, `pipelines/standalone.md`, `scripts/ticket-lint.py` (read in full), `templates/ticket.md`, `tests/acceptance/test_ticket_lint_spec.py`). Also read: the launchers of the ticket agent (`commands/manage.md` Re-spec and Backlog intake, `pipelines/milestone.md`) and the `(docs)` mentions in `docs/guide.md`.
- Checks run: `commands.lint` (exit 0) and the ticket-lint subset of the unit tests. The subset includes `tests/acceptance/test_ticket_lint*.py`, which sits under the acceptance directory: these are subprocess tests of one script, run alone. I did not run the full acceptance suite.
- REPO.md Review checklist: I applied Every diff (CHANGELOG entry present and matching the diff, rule consistency grep, no REPO.md field change), Engine prompts (traced the filing step to the manager; see note 1), Scripts (no destructive steps; git calls only read `repo` from `--spec`), and Shared code (template, no migration needed).
- LSP: not available.
- Doc claims checked against the code: the template comment, the agent Lint paragraph (note 4), the ticket-lint docstring lines 32-35, and the CHANGELOG entry. All are true.
