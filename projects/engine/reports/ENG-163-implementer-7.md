# ENG-163 implementer 7 (rework after Re-spec 1)

Branch `eng-163-lint-review-only-criteria`, tip a0f3cbcccebaaa1d92217f55211fe3c10e34cec4, base origin/main (e385c63). Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-163-lint-review-only-criteria. No origin branch ref existed, so no own-commit check applied.

## Files touched
- scripts/ticket-lint.py: header entry lists exactly the five phrasings; message states the carve-out and names test, build, typecheck, lint.
- agents/ticket.md: runnable-code bullet with carve-out; "Logic a reviewer would have to check by eye" sentence narrowed to text no test can run.
- agents/spec-gate.md: item 2 takes the same rule and carve-out.
- tests/acceptance/test_ticket_lint_spec.py: table test now asserts the criterion's own line (helper `criterion_line`); exit-code assertion kept.
- CHANGELOG.md: entry reworded (exact phrasings, carve-out, spec-gate item 2).

## Tests
- `python3 -m unittest discover -s tests/acceptance -p test_ticket_lint_spec.py`: 20 tests, OK (single file; the full acceptance suite was not run).
- `commands.unit`: 113 tests OK, 36 skipped (discord.py absent). Lint exit 0. Build and codegen are unset.
- Pre-existing tests edited: none (`test_criteria_warnings` untouched).

## Doc claims (quoted)
- ticket.md bullet: "A criterion on runnable code (a script, a migration, bot code, a hook, anything a test can execute) is proven by a test, the build, the typecheck, or lint, never by a reviewer reading the diff. A claim that such code is absent becomes the behavior that would differ if it were present, with a test that fails then. A criterion on text no test can run (an agent, command, or pipeline prompt, a doc, a template, a prose-only Bug's prose) keeps its review-checked form: a prose-only Bug takes the input-scenario criterion of the Explore bullet, and a Docs ticket names each claim review reads against the code. The carve-out does not cover logic the "Logic a reviewer would have to check by eye" bullet moves into a script on a `high` ticket."
- ticket.md by-eye bullet: "On a `high` risk ticket "review reads it" does not meet this rule for logic in text no test can run, and the logic it covers ..." (the following sentence, unchanged, moves that logic into a script).
- spec-gate.md item 2: "A criterion on runnable code (...) is met by a test, the build, the typecheck, or lint; one that only a reviewer reading the diff can meet is a gap at every risk, and a claim that such code is absent is rewritten as the behavior a test sees when it is present. A criterion on text no test can run (a prompt, a doc, a template, a prose-only Bug's prose) may be reviewer-confirmed."
- Lint header and CHANGELOG list "checked by review", "review confirms/checks/reads", "reviewer confirms/checks/reads", "by reading the diff", "by reading the code", the five families of the regex at scripts/ticket-lint.py spec_checks.
- Scope search: spec-gate item 16, ticket.md "Acceptance criteria are observable and testable" and Explore prose-only Bug sentence, review.md and common.md statements were re-read by the Scope list and left unchanged; none allows review-only proof on runnable code or forbids it for prose and Docs criteria. I did not re-grep them beyond the by-eye bullet and item 2.

## Mutation checks
Ran in scratch `mutate-ENG-163` (tip a0f3cbc committed state, no provisioning needed: stdlib only). tree-record of the task checkout before and after: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, empty status listing both times, match. Each break reset with `git checkout -- scripts/ticket-lint.py` and `git diff --exit-code` clean; scratch removed.
- A: drop `warn=True` from the `review-only` rep call (scripts/ticket-lint.py spec_checks). `test_review_only_criteria_warn_per_phrasing`, every row, fails on `assertEqual(code, 0)` ("1 != 0").
- B: report line `first` instead of `n`. Same test fails on the line `assertIn` ("T-001-title.md:30 ... not found", got :28).
- C: rule removed (`if False and ...`). Same test fails on the count assertion ("0 != 1").
- D (rejected alternative: only the checked-by-review family). Rows for reviewer/review and by-reading fail.
- E (rejected alternative: pattern widened to any "review"). `test_review_mention_without_review_proof_does_not_warn` fails on both rows.
- F (rejected alternative: drops the bare "review confirms/checks/reads" form, keeping "reviewer"). Rows "review checks the wiring" and "REVIEW READS the helper" fail.
- `test_review_only_needs_spec` is unchanged since the prior pass and was not re-broken this pass.

## Invariant check
Rules agree across agents: ticket.md, spec-gate item 2, lint message agree; item 16 is stricter and consistent. Other listed invariants untouched (no gh calls, paths, bot, or state format changes).

## Unverified assumptions added
None.

## Out-of-scope findings
The pattern flags non-claims (e.g. ENG-090:35 "by reading the code"); accepted by Scope, warning only.

Status: needs_review
