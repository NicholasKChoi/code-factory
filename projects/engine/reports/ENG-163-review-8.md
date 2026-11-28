# ENG-163 review 8

**Verdict: APPROVE**

Branch `eng-163-lint-review-only-criteria`, tip a0f3cbcccebaaa1d92217f55211fe3c10e34cec4. Diff `origin/main...HEAD`, two commits (88c4da7 and a0f3cbc). This is a full review, not delta mode: review 4 returned NEEDS_SPEC and the ticket was re-specced after it.

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

| # | Criterion | Verdict | Evidence |
|---|-----------|---------|----------|
| 1 | Every phrasing family, in any letter case, warns on the criterion's own line, and the lint exits 0. Table test. | pass | `test_review_only_criteria_warn_per_phrasing` has 7 rows covering all five phrasings and mixed case. The matching criterion is now the second line, so the line assertion can tell `n` apart from the section start. In implementer-7: break A (drop `warn=True`) fails `assertEqual(code, 0)`; B (report `first`) fails the line `assertIn` (got :28, expected :30); C (rule removed) fails the count on every row; D (only the checked-by-review family) and F (drop bare "review") fail the rows they should. The output format `{path}:{line}: warning: {rule}:` (ticket-lint.py:73) matches the asserted substring. |
| 2 | A mention of review that is not a proof claim does not warn, and a test fails if the pattern widens to any "review". | pass | `test_review_mention_without_review_proof_does_not_warn`. Break E in implementer-7 (pattern widened to any "review") fails both rows. |
| 3 | Without `--spec`, the rule does not run. | pass | `test_review_only_needs_spec`. Break F in implementer-3 runs the rule without `--spec` and fails the test. The test has not changed since then. The `--spec` gate in `lint()` has not changed either; the code edited after that break is only the message string. |
| 4 | One warning per matching criterion, and `code-search`/`stale-number` still fire as before. | pass | `count == 1` assertion (break C, plus double-emit break E in implementer-3). `test_criteria_warnings` is untouched in the diff. |
| 5 | The message names test, build, typecheck, and lint, and states the carve-out. The header and CHANGELOG list the same phrasings as the pattern. | pass | Message at ticket-lint.py:290-293. The header (lines 33-37) and the CHANGELOG both list the five forms: "checked by review", "review confirms/checks/reads", "reviewer confirms/checks/reads", "by reading the diff", "by reading the code". That is exactly what `\b(checked by review|review(er)? (confirms\|checks\|reads)\|by reading the (diff\|code))\b` matches. Because of the word boundaries, "checked by reviewer", "prereview checks", and "the codebase" do not match. |
| 6 | The `agents/ticket.md` Write bullet states the rule, the absent-code conversion, and the carve-out with its `high` exception. | pass | agents/ticket.md:125-132. The implementer-7 quote matches the bullet verbatim. |
| 7 | Spec-gate item 2 states the same rule and carve-out, and no statement the Scope search covers contradicts it. | pass | agents/spec-gate.md:43-50. I grepped `agents/`, `commands/`, `pipelines/`, `references/`, and `templates/` for review-proof statements myself. Nothing allows review reading as the only proof for runnable code, and nothing forbids it for prose-only Bug or Docs criteria. I checked: spec-gate item 16 (stricter, `high` only), review.md prose-only Bug and Docs bullets, common.md Processes "review checks that record", manage.md:709 (Chore), and the ticket.md "observable and testable" bullet. |
| 8 | A CHANGELOG `## Unreleased` entry. | pass | I read the entry against the whole branch diff (LESSONS rule). It covers the warning, the unchanged exit code, the ticket-agent rule with its carve-out, and the item 2 change. None of its clauses is stale. |
| 9 | No INVARIANTS.md regressions. | pass | See below. |

Chore checks: the diff edits no pre-existing test assertion; it adds three tests and one helper. The exit code is unchanged because the rule warns only.

## Invariants touched

- **Rules agree across agents:** holds. ticket.md, spec-gate item 2, the lint message and header, and the CHANGELOG all state the same rule and carve-out. Item 16 is stricter at `high` and consistent with it.
- **Merging stays gated:** holds. The diff adds no gh calls.
- **Plugin paths stay portable:** holds. The diff adds no paths; the existing `${CLAUDE_PLUGIN_ROOT}` reference is unchanged.
- **No owner answer is lost:** not touched (no `bot/**` change).
- **State upgrades are never skipped:** not touched (no REPO.md field, state format, or template change).

## Scope

- The `agents/ticket.md` diff has exactly two hunks: the new bullet and the by-eye sentence. The `agents/spec-gate.md` diff touches only item 2.
- `agents/review.md`, `templates/ticket.md`, and every other out-of-scope file are untouched.
- No invented constants.

## Lint

`commands.lint` (through run.sh) exited 0.

I also ran `ticket-lint.py --spec . origin/main` on the ENG-163 ticket itself: exit 0, no warnings.

## Bot reconciliation

Skipped: REPO.md has no `reviewBot` block.

## UI inspection

Not run: `commands.preview` is empty and the diff has no browser UI.

## Non-blocking notes

- **Item 2 does not name the `high` exception.** agents/spec-gate.md:48 says prose criteria "may be reviewer-confirmed" without the ticket.md bullet's exception for logic moved into a script on a `high` ticket. Item 16 in the same file applies at `high` and overrides it, so a spec-gate reader sees both rules. No contradiction.
- **By-eye sentence can be misread.** agents/ticket.md:167 now reads "does not meet this rule for logic in text no test can run". Read alone, that could suggest review reading is enough for runnable code on `high`. The bullet's own first sentence (it requires a test-named criterion) and the new bullet at 125-132 rule that reading out.
- **Unreflowed line.** spec-gate item 2's last edited line ("rewrite. Each search, diff, or test criterion holds in the") was left short, not reflowed. Cosmetic.
- **Known false positives.** The pattern still flags non-claims such as ENG-090:35 ("by reading the code"). Scope accepts this because the rule only warns.

## Coverage

- **Reviewed:** `scripts/ticket-lint.py` (header, `spec_checks`, the `rep` output format), `tests/acceptance/test_ticket_lint_spec.py`, `agents/ticket.md`, `agents/spec-gate.md`, `CHANGELOG.md`.
- **Read for rule consistency:** spec-gate item 16, review.md, common.md, manage.md, tech-lead.md, docs/guide.md.
- **Exemplar comparison:** tests/acceptance/test_lock.py, whose subTest loops the new tests match.
- **Review checklist:** Every diff applied (no REPO.md field change, no migration needed, CHANGELOG present, rule consistency checked). Scripts: the header matches the parsing, and there are no git or destructive steps. Engine prompts: the new rules are read by the ticket and spec-gate agents, and both have their inputs.
- **Not done:** LSP was not used. I ran no acceptance tests, per instructions.
