# ENG-205 review 6

Branch eng-205-review-only-data-is-runnable, tip 119cd2d0841df708970bd06c724b4c87b3fce7b2, reviewed in scratch `review-eng-205-review-only-data-is-runnable` against origin/main (7797143). First review of this ticket (full mode). Diff: `agents/spec-gate.md`, `agents/ticket.md`, `scripts/ticket-lint.py`, `tests/acceptance/test_ticket_lint_spec.py` (+21/-4).

## Blocking findings

None.

## Acceptance criteria

1. Regression test on the printed `review-only` message: **pass**. `test_review_only_message_says_data_in_a_source_file_is_runnable` (test_ticket_lint_spec.py:155) lints a ticket with a "checked by review" criterion and asserts the output holds "data held in a source file (a list, a table, a set) is runnable and needs a test" (:157) and "Scope fix the set's size and boundary cases" (:158). Neither string can come from the criterion text or the docstring (docstring wording differs: capital "Data", colon, and "has Scope\n fix" wraps), so only the `review-only` message (ticket-lint.py:374-379) can satisfy them. Implementer record: fails at base 77971430 on :157 with base ticket-lint.py restored.
2. Prose sites input scenario: **pass**. For a review-checked "TypeScript list covers a whole real-world set" criterion, base prose at all three sites (ticket.md:142-143, spec-gate.md:47-48, ticket-lint.py docstring :39-40 at origin/main) allowed the review-checked form via the "text no test can run" carve-out and said nothing of data. The changed prose at all three sites states data in a source file is runnable, a test that loads it proves it, and a completeness claim needs Scope to fix the set's size and boundary cases; combined with each site's existing "runnable code is proven by a test, not a reviewer" sentence, the scenario's criterion no longer keeps its review-checked form. The three statements agree (spec-gate phrases the last part as "without ... is a gap", the gate's form of the writer's rule). Record: the implementer report quotes base and changed sentences for ticket.md and spec-gate.md with base SHA 77971430; see note 1 on the docstring.
3. `review-only` trigger unchanged: **pass**. The regex at ticket-lint.py:373 is untouched; the test-file diff only adds lines 155-159, no pre-existing assertion changed.
4. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Rules agree across agents (agents/**): holds. Grepped agents/, commands/, pipelines/, references/, templates/, docs/, README.md for "no test can run", "review-checked", "reviewer-confirmed", "review-only", "source file": the only carve-out statements are the three edited sites; spec-gate item 16 and ticket.md :187-193 are the `high`-risk decision-logic rule the ticket keeps, and the new sentence does not contradict them (data in source is runnable, decision logic in prose moves to a script; both route to a test).
- State upgrades are never skipped: no REPO.md field, state format, or layout change; holds.
- Merging stays gated: no gh pr call added; holds.
- Plugin paths stay portable: no paths added; holds.

## Contract

- spec-checklist: Contracts (no Key surface changes), Scope (Out of scope respected: no detection of data-in-source criteria, no trigger change), Naming (test name states its check), Engine invariants (above): all pass.
- Ticket Scope: ENG-203's `sibling-overlap` docstring paragraph untouched. `Docs:` line's `scripts/ticket-lint.py` exists. No invented constants; Open questions none.
- Bug type: regression test failing at base on the assertion naming the bug (:157) is recorded; the fix is at the cause (the message and rule statements), as Context names.
- Mutation record: `mutation-items.sh <task checkout> origin/main` prints `at 119cd2d0841df708970bd06c724b4c87b3fce7b2 e9c840d17ea9e404`, equal to implementer-5's quoted hash. Items :155 test, :157 assertion, :158 assertion each have a row failing on their own line (:155's on :157, inside the test). No earlier acceptance-test report exists.
- No pre-existing test edited.

## Linter

`commands.lint` in the scratch: exit 0, no output (bash -n, py_compile, shellcheck all clean).

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## Conventions

- Test sits beside the other `review-only` tests on the `lint` helper; `self.lint(...)[1]` matches siblings at test_ticket_lint_spec.py:64, :136, :164.
- Message text joined as adjacent string literals like the existing message; docstring indentation matches the paragraph.
- Shipped-artifact hygiene: no ticket ids or factory pointers in code or commit messages.
- No REVIEW.md at repo root.

## UI inspection

Not run: no browser UI (`commands.preview` empty) and the diff changes none.

## Non-blocking notes

1. Criterion 2's record omits the docstring's base sentence (implementer-5 "Bug record" quotes only ticket.md and spec-gate.md, and quotes the changed docstring sentence with an ellipsis). I verified it from the diff instead: base ticket-lint.py:39-40 at 7797143 reads "and one on text no test can run (a prompt, a doc, a prose-only Bug's prose) may keep it.", which lets the scenario's criterion keep its review-checked form. Not bounced because the evidence is the removed diff line itself and a rework would change no code.
2. agents/spec-gate.md:51: "Flag vague ones and propose a rewrite." now follows the data sentence, so "vague ones" reads less clearly as vague text criteria than at the base. Also short rewrapped lines at spec-gate.md:51 ("propose a") and ticket.md:146 ("A prose-only"). Cosmetic.
3. The branch has two commits with the same subject (ada698c5, 119cd2d0, the second trims two assertions); squash merge folds them.

## Coverage

Reviewed all four changed files in full context, the `lint` helper and sibling tests, and every other statement of the carve-out across agents/, commands/, pipelines/, references/, templates/, docs/, README.md. Did not run acceptance tests (per role); judged the test by reading and by the implementer's run and mutation record. REPO.md Review checklist: Every diff, Engine prompts, Scripts sections applied; no shell, git, or destructive steps in the diff. No LSP used (prose and a string change only).

## Verdict
verdict: APPROVE
tip: 119cd2d0841df708970bd06c724b4c87b3fce7b2
