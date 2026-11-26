# ENG-151 review (9)

Branch `eng-151-verdict-py`, tip `30fef3ef21bb7e6a67750e956ce19b9515f4a9cc`, base `origin/main`. Full review after Rework 2. The delta since review-7's bounce at `2e836a0` is commit `30fef3e`, which adds one line to `tests/acceptance/test_verdict.py`. Production code (`scripts/verdict.py`, `allow.sh`, `init.md`, `upgrade.md`, `CHANGELOG.md`) is unchanged since review-7 reviewed it in full. I re-read it at this tip.

**Verdict: APPROVE**

## Rework 2 Required fixes

- Spec-gate NEEDS_SPEC row with no Spec gaps item: **landed verbatim** at `tests/acceptance/test_verdict.py:247`: `("spec-gate", "## Verdict\nverdict: NEEDS_SPEC\ngaps: 0 owner=0 mechanical=0\n", "requires a ## Spec gaps item")`. I ran this fixture through the CLI at the tip. It exits 3 with `verdict.py: unparsed: spec-gate: NEEDS_SPEC requires a ## Spec gaps item`.
- Mutation record: `reports/ENG-151-implementer-8.md` records the break: delete `verdict.py:324`. Only the new row fails, with `AssertionError: 0 != 3`, and the file was reset afterwards. This matches my trace. With line 324 gone, `has_gaps_section` is False, so the every-agent rule passes. The `gaps` key is present, and `"0 owner=0 mechanical=0"` equals `gaps_summary([])`, so the report would parse and exit 0.
- The change touches nothing else.

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

1. Every agent and word parses; spec-gate `APPROVE` and `ready` exit 3: **pass** (`test_every_agent_and_word_parses`, `test_other_agents_word_and_wrong_case`).
2. Unparsed shapes exit 3 with empty stdout and an `unparsed:` line; fenced headings are ignored: **pass** (`test_unparsed_shapes`, `test_missing_file`, `test_fenced_headings_are_ignored`).
3. Repeatable keys keep report order; the unknown key is kept and printed: **pass** (`test_repeatable_keys_keep_order_and_unknown_key_kept`).
4. Fix and Gap items, the `section.*` lines, and the spec-gate `gaps=` line: **pass** (`test_fix_and_gap_items`, `test_spec_gate_gaps_key_and_section_line`).
5. (respec 1) Fences in items, a column-0 fence, and an unclosed fence: **pass** (`test_fences_in_items`, `test_unclosed_fence_hides_the_block`).
6. (respec 2) Criterion lines: **pass** (`test_criterion_lines`).
7. (respec 2) Every cross-field rule has a failing fixture, and the three allowed shapes pass: **pass**. The last uncovered rule (`verdict.py:324`) now has row `:247`. Every other rule in `RULES` (`verdict.py:322-419`) has a row in `test_broken_rules_name_the_rule`, as review-7 traced. The allowed shapes are covered by `test_allowed_shapes`.
8. (respec 2) Plain `allow.sh` writes the rule: **pass** (`VerdictAllowTest`). The full suite passing is **unverified**: review runs no acceptance tests. Implementer-8 records 706 passing.
9. One argument, and agent `simplify`, exit 2: **pass** (`test_usage`).
10. `py_compile` passes: **pass**. `commands.lint` exits 0 at the tip. The acceptance suite is **unverified** (see 8).
11. CHANGELOG entry: **pass**.
12. No INVARIANTS.md regressions: **pass**.

## Invariants

- Merging stays gated: **holds**. `verdict.py` only reads a file and prints. It makes no `gh` call and no write.
- Rules agree across agents: **holds**. `WORDS` and the rules are unchanged since review-5 and review-7, which checked them against design/M4.md. The `allow.sh`, `init.md` and `upgrade.md` lists agree.
- Plugin paths stay portable: **holds**.

## Mutation-record check

The item in the delta is the new row `:247`. Its failing break is in implementer-8, the newest implementer report. Every other test item on the branch keeps its break in implementer-6, and neither those tests nor the code they cover changed after that record. There are no acceptance-test reports for this ticket.

## Bot reconciliation

REPO.md has no `reviewBot` block, so the bot was skipped.

## Non-blocking notes

These carry over from review-7, unchanged:

- `verdict.py:56`: the docstring's `Verdict(...)` signature omits `has_gaps_section` and `groups`.
- `verdict.py:196-197`: the "repeated group is unparsed" rule is not stated in the docstring.
- `verdict.py:92`: `PR_VALUE` has no row for a wrong sha length or case, or an action other than `new`/`update`.
- `verdict.py:87`: a value preceded by two spaces after the colon is accepted, because the value is stripped.

## Coverage

- Files reviewed at the tip: `scripts/verdict.py` and `tests/acceptance/test_verdict.py` (both in full). The rest of the branch diff is unchanged since review-7.
- Test-file diff across the branch since `980135c` (+48/-15): it only adds rows and reason assertions. No test was weakened.
- Lint: `commands.lint` exit 0.
- REPO.md Review checklist: Every diff and Scripts were applied, with nothing new in the delta.
- UI inspection: not applicable (no UI; `commands.preview` is empty).
- LSP was not available.
- Not run: acceptance tests and mutations. I ran one fixture through `scripts/verdict.py` to confirm the new row.
