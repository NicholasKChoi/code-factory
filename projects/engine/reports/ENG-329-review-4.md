# ENG-329 review

Branch `eng-329-verdict-py-headless-block` at `068a108bc0d0ca93f2193970dc9fbd6d41a70b5b`, full diff against `origin/main` (3d08a86).

## Blocking findings

None.

## Acceptance criteria

1. **Pass.** `HeadlessTest.test_headless_block_parses_like_a_headed_one_and_warns` runs the CLI with three tails (none, blank lines, whitespace-only line) and checks exit 0, stdout equal to the headed report's, the exact warning, and empty stderr for the headed report. The implementer records it failing at the base on the returncode assertion with `no ## Verdict heading`, which is the bug.
2. **Pass.** `test_sections_end_where_the_headless_block_starts` checks the parsed fix text exactly. My probe of the same shape gave one item with no block line.
3. **Pass.** The table in `test_a_headless_block_that_does_not_parse_reports_the_missing_heading` covers all five named cases and five more, and compares the whole stderr line; `bad` checks exit 3 and empty stdout. The unclosed-fence row has a blank line between the fence and the block, so it depends on the fence check. The record has a failing break for the fence, word, and rule checks.
4. **Pass.** I read the `references/common.md` bullet and both header additions against `parse_text`, `parse_block`, and `main`; each sentence is true.
5. **Unverified in full.** `test_load_budget.py` and `test_allow_coverage.py` pass (run through `commands.lint`). Review does not run the acceptance suite, and the implementer did not run all of it. The implementer reports three failures in `test_run_pass.py` and `test_simplify_proof.py` that also occur at the base. CI must confirm the suite.
6. **Pass.** See Invariants.

## Invariants

- **Rules agree across agents**: holds. The grammar is stated in `references/common.md` and the script header, and both changed. The `no ## Verdict heading` routing in `commands/manage.md` Rules and in `common.md` stays true, because every failed headless parse reports exactly that reason. The agents' Report sections still tell agents to write the heading.
- **Merging stays gated**: holds. The parser is read-only, and a headless block goes through the same `parse_block` and `check_rules` as a headed one.
- **Plugin paths stay portable**: holds. No plugin path is added.
- **State upgrades are never skipped**: not touched. No `REPO.md` field, state file, or layout changes.

Spec checklist: the applicable items hold. Nothing out of scope is implemented, and no constant is invented.

## Contract and correctness checks

- **Bug type**: the fix is at the cause the ticket names (the no-heading branch of `parse_text`).
- **Mutation record**: `mutation-items.py check` printed nothing and exited 0. I read the item and claim rows: each failing line is the item's own assertion, and each claim in the three test names has a row.
- **Existing tests**: none edited.
- **Library callers**: `rework.py` and `run-pass.py` were read at their `parse` calls. They use the returned word and keys, so a headless report routes like a headed one.
- **Probes of `parse_text`** (agent `review`):
  - Unparsed with `no ## Verdict heading`: an empty file, only blank lines, a block directly under another heading, a block inside a closed fence, a block directly under a closing fence line, fixes with no blank line before the block, and a block split by a blank line.
  - Parsed as headless: a report that is only the block, a block after a closed fence, a fenced `## Verdict` followed by a headless block, and CRLF line endings.
  - Unchanged: a headed report with a broken block and a report with two headings keep their own reasons.

## Linter

`commands.lint` ran with no issues. `shellcheck` is absent here and was skipped; the diff changes no shell file. `migration-check.py` exited 0.

## Bot reconciliation

`REPO.md` has no `reviewBot` block; skipped.

## Non-blocking notes

- `scripts/verdict.py` header, Library paragraph: the `Verdict(...)` field list does not name the new `headless` field. It already left out `has_gaps_section`, `groups`, and `mutation_rows`, and only `main` reads `headless`.
- A block under a wrong-level heading (`### Verdict`, a blank line, then the block) now parses with the warning. This follows from the ticket's rule.

## Coverage

- Reviewed: `scripts/verdict.py`, `references/common.md`, and `tests/acceptance/test_verdict.py`.
- `REPO.md` Review checklist: applied Every diff, Engine prompts, and Scripts. The change adds no git command, destructive step, or process.
- UI inspection: not applicable, no UI and no `commands.preview`.
- There is no `REVIEW.md`, and the ticket has no milestone design.

## Verdict
verdict: APPROVE
tip: 068a108bc0d0ca93f2193970dc9fbd6d41a70b5b
