# ENG-151 review (5)

Branch `eng-151-verdict-py`, tip `980135cb77f3d1092f6657a9fe1b6e0db80d04c3`, base `origin/main`. Full review (first review of this ticket).

**Verdict: REQUEST CHANGES**

## Blocking findings

1. `tests/acceptance/test_verdict.py:220-243` - test / contract - Criterion 7 says "Each cross-field rule in Scope 2a has a failing fixture that exits 3 with the rule named on stderr", with the listed cases as a minimum. Several rules have no fixture. Deleting any of these checks leaves the whole suite green:
   - `verdict.py:325`: spec-gate NEEDS_SPEC with no `gaps` key.
   - `verdict.py:331`: ticket WRITTEN with no `ticket` key, or no `questions` key.
   - `verdict.py:333`: ticket `risk` value outside low|standard|high.
   - `verdict.py:334`: ticket `questions` that is not a non-negative integer.
   - `verdict.py:339`: implementer `needs_review` with no `tip`.
   - `verdict.py:408`: the `docs` agent's rules at all.
   - `verdict.py:345`: review REQUEST_CHANGES or NEEDS_SPEC with no `tip`.
   - `verdict.py:352`: `text-only` with a value other than yes or no.
   - `verdict.py:358`: `text-only: no` when every not-done fix is `(text)`.
   - `verdict.py:365`: acceptance-test PASS with no `tip`.
   - `verdict.py:373`: suite FAIL with no `sha` or `environment`.
   - `verdict.py:374-375`: suite `environment` outside ok|mismatch, on PASS and on BLOCKER.
   - `verdict.py:385`: one task id in two `fail:` lines.
   - `verdict.py:389`: a suite fix under no `### ` group.
   - `verdict.py:390`: an empty `### ` group.
   - `verdict.py:92`: `pr:` number 0.
   - `verdict.py:398`: a malformed `pr:` on a word other than OPENED.

   Why it matters: these rules are what the driver relies on to reject a bad report, and nothing stops a regression in them.

   Direction: add one row per rule to `cases` in `test_broken_rules_name_the_rule`. Build each row from a `VALID` entry that exits 0 today, with exactly one change, and assert the rule's stderr substring. Each row fails on the break of the line named above. It exits 0 with the break (or 1, a KeyError traceback, for the `:325` and `:351` reads), and 3 at the tip. Examples:
   - `("ticket", "...verdict: WRITTEN\nticket: t.md\nrisk: medium\nquestions: 0\n", "risk")` fails when `:333` is deleted.
   - `("suite", suite_fail("## Required fixes\n\n### ENG-1\n\n- [ ] x\n\n", ["ENG-1 impl-defect", "ENG-1 stale-test"]), "more than one")` fails when `:385` is deleted.
   - `("suite", suite_fail("## Required fixes\n\n- [ ] y\n\n### ENG-1\n\n- [ ] x\n\n", ["ENG-1 impl-defect"]), "no ### group")` fails when `:389` is deleted.
   - `("suite", suite_fail("## Required fixes\n\n### ENG-1\n\n", ["ENG-1 impl-defect"]), "has no item")` fails when `:390` is deleted.
   - `("suite", "## Verdict\nverdict: BLOCKER\nenvironment: bad\n", "environment")` fails when `:374-375` is deleted.
   - `("tech-lead", "## Verdict\nverdict: OPENED\npr: ENG-1 0 abc1234 new\n", "pr value")` fails when `[1-9][0-9]*` is loosened to `[0-9]+` at `:92`.
   - `("tech-lead", "## Verdict\nverdict: NOT_LINEAR\npr: ENG-1 12 xyz new\n", "pr value")` fails when the `:398` loop is limited to OPENED.
   - `("review", rc("text-only: no\n", fixes="## Required fixes\n\n- [ ] a.py:1 - w (text)\n"), "every not-done fix")` fails when `:358` is deleted.
   - `("docs", "## Verdict\nverdict: bounced\n", "reason")` fails when `RULES["docs"]` is mapped to a no-op.

2. `reports/ENG-151-implementer-1.md` Mutation checks - test - Many items the implementer's tests add have no failing break in the record. The record lists only nine aggregate breaks, so these items have no entry:
   - `test_every_agent_and_word_parses`.
   - `test_no_trailing_newline_and_trailing_blanks`, both statements.
   - `test_other_agents_word_and_wrong_case`, both rows.
   - `test_unparsed_shapes` rows "no block", "two blocks", "non-key line after", "heading after", "verdict not first", "two fixes sections", "two gaps sections", "stray in fixes" and "stray in gaps". Only "key twice" and "fixes not last" have an entry.
   - `test_missing_file`.
   - `test_repeatable_keys_keep_order_and_unknown_key_kept`.
   - `test_fix_and_gap_items`, and each of its assertions: done, text, task None, tags, gap text, and both CLI lines.
   - `test_spec_gate_gaps_key_and_section_line`.
   - `test_allowed_shapes`, all four statements.
   - `test_usage`, all three assertions.
   - `VerdictAllowTest`.

   "Fence detection off (2 fail)" does not say which two of `test_fenced_headings_are_ignored`, `test_unclosed_fence_hides_the_block` and `test_fences_in_items` (both assertions) failed, so those items have no entry either.

   Why it matters: without a recorded break per item, nothing shows these assertions can fail.

   Direction: re-run the mutation check per item and record each as item -> break -> failing assertion. Include a realistic wrong implementation where a test name states a choice. Examples:
   - `vi = verdicts[-1]` with the count check removed, for "two blocks".
   - Skip blank lines in the Required fixes body without starting a new item, for "stray in fixes".
   - Require `tip` on every review word, for the review BLOCKER row of `test_allowed_shapes`.
   - Drop `pairs` order, so keys print sorted, for the repeatable-keys CLI assertion.
   - Use `endswith("owner]")` and so on, or swap the owner and mechanical tags, for the tags assertion.
   - Remove the `verdict.py` line from `allow.sh`, for `VerdictAllowTest`.

3. `CHANGELOG.md:5` - contract (text) - "init and upgrade look up its rule" says more than the code does. `commands/init.md:177` only lists `verdict.py` in the base rule group; init looks nothing up. Only `commands/upgrade.md:38` looks the rule up.

   Facts to keep:
   - `allow.sh` always allows it.
   - init names it.
   - upgrade looks up its rule.
   - everything else in the entry, unchanged.

   Replace "`allow.sh` always allows it, and init and upgrade look up its rule." with:
   "`allow.sh` always allows it, init lists it in the base rule group, and upgrade looks up its rule."

## Spec gaps

None.

## Acceptance criteria

1. Every agent and word parses; APPROVE for spec-gate and `ready` exit 3: **pass**. Evidence: `test_every_agent_and_word_parses` and `test_other_agents_word_and_wrong_case`, read against `verdict.py:258`.
2. Unparsed shapes exit 3 with empty stdout and an `unparsed:` line; fenced `## Verdict` and `## Required fixes` are ignored: **pass**. Evidence: `test_unparsed_shapes`, `test_missing_file` and `test_fenced_headings_are_ignored`; code at `verdict.py:238-291`.
3. Repeatable `fail:` and `pr:` values keep report order; the unknown key is kept and printed: **pass**. Evidence: `test_repeatable_keys_keep_order_and_unknown_key_kept`.
4. Fix text, done state, group, Gap tags, `section.*` counts, and the spec-gate `gaps=` line: **pass**. Evidence: `test_fix_and_gap_items` and `test_spec_gate_gaps_key_and_section_line`.
5. (respec 1) Indented fence kept in `text`; column-0 fence and unclosed fence exit 3: **pass**. Evidence: `test_fences_in_items` and `test_unclosed_fence_hides_the_block`; code at `verdict.py:153-164`.
6. (respec 2) The criteria list parses, and the three bad forms exit 3: **pass**. Evidence: `test_criterion_lines`.
7. (respec 2) Each Scope 2a cross-field rule has a failing fixture: **fail**. The listed minimum is present, but many rules have none (finding 1). The three allowed shapes are tested.
8. (respec 2) Plain `allow.sh` writes the rule, and other acceptance tests still pass: **pass** for the rule (`VerdictAllowTest`). The full suite is **unverified** by me, because review runs no acceptance tests. The implementer records 706 OK.
9. One argument, and agent `simplify`, exit 2: **pass**. Evidence: `test_usage` and `verdict.py:424`.
10. `py_compile` passes: **pass** (commands.lint ran clean). The acceptance suite passing is **unverified** (same reason as 8).
11. CHANGELOG entry: **pass**. The entry exists; its wording is fixed in finding 3.
12. No INVARIANTS.md regressions: **pass** (below).

## Invariants

- **Merging stays gated: holds.** `verdict.py` only reads a file and prints; it makes no `gh` call and no write.
- **Rules agree across agents: holds.** `WORDS` (`verdict.py:74-83`) matches design/M4.md Contracts "Verdict block" exactly. The upgrade.md cost sentence is the ticket's dictated text, and the init and upgrade lists agree with `allow.sh:69`.
- **Plugin paths stay portable: holds.** The commands name `verdict.py` by file name only.
- **State upgrades are never skipped: not touched.** No REPO.md field or state format changes.

## Bot reconciliation

REPO.md has no `reviewBot` block, so the bot was skipped.

## Non-blocking notes

- `verdict.py:196-197`: a repeated `### <task id>` group is unparsed. This rule is not in the ticket grammar (which says a fix takes the nearest heading) and not in the module docstring (which the ticket says states the whole contract). Either drop the rule or state it in the docstring.
- `verdict.py:56`: the docstring's `Verdict(...)` signature leaves out `has_gaps_section` and `groups`.
- `test_unparsed_shapes` asserts no reason substring. Two rows can pass for a different reason than their name: "two blocks" is also caught by the block parse seeing the second `## Verdict` as a non-key line. Passing a reason (`"more than one ## Verdict"` and so on) would pin each rule.
- `verdict.py:353-359`: with every fix done, `text-only: yes` passes vacuously and `text-only: no` is unparsed. This follows the ticket's literal wording.
- The upgrade.md sentence "without the `verdict.py` rule every gate agent's verdict check is denied" describes the agents as ENG-150 will make them; nothing runs the check yet. The ticket dictates this text.

## Coverage

- Files reviewed: `scripts/verdict.py`, `tests/acceptance/test_verdict.py`, `scripts/allow.sh`, `commands/init.md`, `commands/upgrade.md`, `CHANGELOG.md`.
- Compared against: the exemplar `scripts/drive-cost.py` (docstring header, stdlib-only CLI shape; it matches), `tests/acceptance/test_upgrade_plan.py:173-190` (the allow-test shape; `VerdictAllowTest` matches) and design/M4.md Contracts.
- Lint: commands.lint ran clean (bash -n, py_compile, shellcheck).
- REPO.md Review checklist: Every diff and Scripts were applied. No REPO.md field changed. Readers of the always-allowed list (upgrade.md, init.md, allow.sh header) were all updated. `test_pass_context.py:232` lists only its own rules.
- UI inspection: not applicable (no UI, and `commands.preview` is empty).
- The LSP tool was not available.
- Not run: acceptance tests (the review role runs none), and no mutations (the record check reads the implementer's report only).
