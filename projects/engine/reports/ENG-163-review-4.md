# ENG-163 review 4

**Verdict: NEEDS_SPEC**

Branch `eng-163-lint-review-only-criteria`, tip 88c4da72ca9cd9ba7f80795559ced72ea8027bd4, diff `origin/main...HEAD` (one commit). Full review, not delta mode.

## Spec gaps (NEEDS_SPEC)

1. **The new `agents/ticket.md` rule contradicts spec-gate item 2 and the factory's prose-criterion rules.** Invariant "Rules agree across agents" fails.
   - New bullet, `agents/ticket.md:125-127`: "A criterion is proven by a test, the build, the typecheck, or lint, never by a reviewer reading the diff."
   - `agents/spec-gate.md:42` (item 2, Testable criteria): "Each acceptance criterion has an observable outcome a test **or reviewer** can confirm." Spec-gate passes the exact criterion the ticket agent is now told never to write.
   - `agents/ticket.md:52-56` (prose-only Bug) and `agents/review.md:110-114` say that for a prose-only fix, review checks the quoted base and changed prose. That is proof by a reviewer reading.
   - `agents/review.md` (Docs type) says review reads every changed sentence against the code.
   - Repo `CLAUDE.md` forbids tests that assert prompt wording. So a prompt-only criterion can only be met by a reviewer reading, and the new bullet forbids writing one. This ticket's own criterion 5 is an example.
   - The ticket says "spec-gate already states the rule (item 2 and the untested-hotspots item)". It does not. Item 2 allows reviewer confirmation, and item 16 rejects review-only proof only for `high` risk.
   - The implementer cannot fix this inside the contract. Scope prescribes the bullet's content, and it puts `agents/spec-gate.md` and any other `agents/ticket.md` edit out of scope.
   - **What the spec must decide:** narrow the bullet or align spec-gate in this ticket. Narrowing could mean: criteria on runnable code (scripts, migrations, bot, hook) are proven by a test, build, typecheck, or lint, while criteria on prompt, doc, or prose-only Bug text keep their existing review-checked form. Aligning would bring `agents/spec-gate.md` item 2 into scope with the same carve-out. Either way the ticket must name the carve-out for prose and Docs criteria.
   - **Who decides:** the ticket agent on a re-spec. Ask the owner only if the carve-out itself is in doubt.

## Blocking findings

- `tests/acceptance/test_ticket_lint_spec.py:147` - test - The assertion `self.assertEqual(code, 0)` in `test_review_only_criteria_warn_per_phrasing` has no failing break in the implementer's record (`ENG-163-implementer-3.md`, Mutation checks A-F). None of those breaks makes the lint exit non-zero, so every one leaves this assertion passing. The assertion can fail, but the record does not show it. Every assertion the diff adds needs a break that fails on it. Direction: record a break in `scripts/ticket-lint.py` `spec_checks` that drops `warn=True` from the `review-only` `rep` call. The exit code then goes from 0 to 1, and `assertEqual(code, 0)` fails before the count assertion runs. Record that it failed on this assertion.

## Acceptance criteria

| # | Criterion | Verdict | Evidence |
|---|-----------|---------|----------|
| 1 | Each phrasing family, any case, warns on that criterion's line; exit 0; table test | pass | `test_review_only_criteria_warn_per_phrasing` has 7 subTest rows covering all three families and mixed case. Breaks A, B and D in the record fail it. I checked the line by running the branch's `ticket-lint.py --spec . origin/main` over the engine tickets dir: each `review-only` warning names the matching criterion's line (e.g. ENG-156:47, ENG-133:107). Exit 0 is asserted but its break is missing (blocking finding above). |
| 2 | A review mention that is not the proof does not warn; test fails if widened to any "review" | pass | `test_review_mention_without_review_proof_does_not_warn`; break C fails both rows. |
| 3 | Without `--spec`, no rule | pass | `test_review_only_needs_spec`; break F. |
| 4 | Once per criterion; `code-search`/`stale-number` unchanged | pass | `count == 1` assertion, break E. `test_criteria_warnings` is untouched. |
| 5 | `agents/ticket.md` Write states the rule | pass on text, but see Spec gap 1 | The bullet is present at `agents/ticket.md:125-127` with both sentences. |
| 6 | CHANGELOG entry | pass | The `## Unreleased` entry covers the warning, the unchanged exit code, and the ticket-agent rule. Checked against the whole branch diff. |
| 7 | No INVARIANTS.md regressions | fail | "Rules agree across agents" fails (Spec gap 1). |

## Invariants touched

- Rules agree across agents (agents/**): does **not** hold. See Spec gap 1.
- Merging stays gated (agents/**, scripts/**): holds. The diff adds no gh calls.
- Plugin paths stay portable: holds. The diff adds no paths.
- No owner answer is lost: not touched (no `bot/**` change).
- State upgrades are never skipped: not touched (no REPO.md field, state format, or template change).

## Chore checks

- Existing test assertions: the diff only adds three tests. No pre-existing test is edited.
- Owner-visible behavior: none. The change adds one lint warning, and the exit code is unchanged because `warn=True`.

## Lint

`commands.lint` exit 0 (bash -n, py_compile, shellcheck).

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Non-blocking notes

- **False positives on existing tickets.** On the engine tickets the pattern flags ENG-090:35 ("find callers by reading the code"). That line is a rule the prompt states, not a proof claim. It also flags ENG-068:68, where the phrase sits inside a quoted example scenario. The pattern is the one Scope prescribes and the rule only warns, so this is noted only.
- **Header and CHANGELOG list fewer phrasings than the regex matches.** Both list "reviewer confirms/checks/reads", but the regex also matches the bare "review confirms/checks/reads" (e.g. the "REVIEW READS" test row). They say less than the code does, not more, so this is not blocking. "review(er) confirms/checks/reads" would be exact.
- **Line attribution is untested.** No test asserts the warning's line number. A wrong-line mutation (e.g. reporting `first`) would pass every test. I verified the line by running the script. Asserting `T-001-title.md:<line>: warning: review-only` in the table test would pin it.

## Coverage

- **Files reviewed:** `scripts/ticket-lint.py` (header and `spec_checks`), `tests/acceptance/test_ticket_lint_spec.py`, `agents/ticket.md`, `CHANGELOG.md`.
- **Read for rule consistency:** `agents/spec-gate.md` items 2 and 16, and `agents/review.md` (prose-only Bug and Docs).
- **Review checklist:** Every diff applied (no REPO.md field change, no migration needed, CHANGELOG present, rule consistency → Spec gap 1). The Scripts section applied: the header matches the parsing, and there are no git commands or destructive steps. The Engine prompts section applied: the bullet is read by the ticket agent only.
- **Not done:** LSP is unavailable. Per instructions, I ran no acceptance tests.
