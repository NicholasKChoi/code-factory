# ENG-151 review (7)

Branch `eng-151-verdict-py`, tip `2e836a03dcc45c205748a5f404585380bf7af859`, base `origin/main`. This is the gate that bounced Rework 1 (review-5 at `980135c`), so it ran in full. Delta since the bounce: `ddbaa2f`, `18fdd76` and `2e836a0` (`tests/acceptance/test_verdict.py`, `CHANGELOG.md`, one line of `scripts/verdict.py`).

**Verdict: REQUEST CHANGES**

## Rework 1 Required fixes

- Failing fixtures for the rules review-5 listed as uncovered: **landed**. Every rule review-5 listed now has a row in `test_broken_rules_name_the_rule` (lines 246-274), and each row asserts the rule's own message. I traced each row against `verdict.py`: deleting the check it targets makes the row exit 0 or 1, and at the tip it exits 3.
- Per-item mutation record: **landed**. `reports/ENG-151-implementer-6.md` Mutation checks records a break for each item.
- `CHANGELOG.md:5` (text): **landed verbatim**.

## Blocking findings

1. `tests/acceptance/test_verdict.py:224-275` - test / contract - Criterion 7 requires a failing fixture for every Scope 2a cross-field rule. The spec-gate rule "NEEDS_SPEC requires gaps" (`verdict.py:324`) still has none. Review-5 also missed this one. Both spec-gate rows, `:224` and `:246`, include `GAPS`. So if `:324` is deleted, the suite stays green, and a spec-gate NEEDS_SPEC report with no Spec gaps item and `gaps: 0 owner=0 mechanical=0` parses: line 326 then compares `"0 owner=0 mechanical=0"` with the summary of an empty list, and they are equal. I ran this fixture through the CLI at the tip; it exits 3 with `spec-gate: NEEDS_SPEC requires a ## Spec gaps item`.

   Why it matters: the driver would route a spec-gate NEEDS_SPEC that carries no gaps to copy into the ticket, and no test stops that regression. The implementer's record (R0-R49) has no break for this check either.

   Direction: add this row to `cases`:
   `("spec-gate", "## Verdict\nverdict: NEEDS_SPEC\ngaps: 0 owner=0 mechanical=0\n", "requires a ## Spec gaps item")`
   - At the tip it exits 3 with that message.
   - With `verdict.py:324` deleted it exits 0, so the row fails.

   Record the break in the implementer report.

## Spec gaps

None.

## Acceptance criteria

1. Every agent and word parses; `APPROVE` for spec-gate and `ready` exit 3: **pass**. Evidence: `test_every_agent_and_word_parses` and `test_other_agents_word_and_wrong_case`. Both rows now assert "not one of".
2. Unparsed shapes exit 3 with empty stdout and an `unparsed:` line; fenced headings are ignored: **pass**. Evidence: `test_unparsed_shapes`, where each row now asserts its own reason; `test_missing_file`; `test_fenced_headings_are_ignored`.
3. Repeatable keys keep report order; the unknown key is kept and printed: **pass**. Evidence: `test_repeatable_keys_keep_order_and_unknown_key_kept`.
4. Fix and Gap items, the `section.*` lines, and the spec-gate `gaps=` line: **pass**. Evidence: `test_fix_and_gap_items` and `test_spec_gate_gaps_key_and_section_line`.
5. (respec 1) Fences in items, a column-0 fence, and an unclosed fence: **pass**. Evidence: `test_fences_in_items` and `test_unclosed_fence_hides_the_block`.
6. (respec 2) Criterion lines: **pass**. Evidence: `test_criterion_lines`. The `2e836a0` removal is safe. `text` is stripped before the match, so `criterion: 2:` and `criterion: 2:   ` both lack the `": "` the regex needs and never match, and the empty-text guard was dead.
7. (respec 2) Every cross-field rule has a failing fixture: **fail**. The spec-gate NEEDS_SPEC gaps-item rule has none (finding 1). Every other rule has one, and the listed minimum and the three allowed shapes are present.
8. (respec 2) Plain `allow.sh` writes the rule: **pass** (`VerdictAllowTest`). The full suite passing is **unverified**: review runs no acceptance tests. Implementer-6 records 706 passing.
9. One argument, and agent `simplify`, exit 2: **pass** (`test_usage`).
10. `py_compile` passes: **pass**. `commands.lint` ran clean. The acceptance suite is **unverified**, for the same reason as 8.
11. CHANGELOG entry: **pass**. The corrected wording matches `allow.sh:69`, `commands/init.md:177` and `commands/upgrade.md:38`.
12. No INVARIANTS.md regressions: **pass**.

## Invariants

- Merging stays gated: **holds**. `verdict.py` reads one file and prints; it makes no `gh` call and no write.
- Rules agree across agents: **holds**. `WORDS` is unchanged since review-5, which checked it against design/M4.md. The init, upgrade and allow.sh lists agree.
- Plugin paths stay portable: **holds**.

## Bot reconciliation

REPO.md has no `reviewBot` block, so the bot was skipped.

## Non-blocking notes

- `verdict.py:56` and `:196-197` are carried over from review-5. The docstring's `Verdict(...)` signature leaves out `has_gaps_section` and `groups`. A repeated `### <task id>` group is unparsed, but neither the docstring nor the ticket grammar states that rule.
- `verdict.py:92` `PR_VALUE`: no row has a sha of the wrong length or case, or an action other than `new|update`. Loosening the sha to `[0-9a-f]+` or the action to `\S+` would stay green. The pr-format rule does have fixtures (`:240`, `:273`, `:274`), so this is not blocking.
- `verdict.py:87` `KEY_LINE`: `verdict:  APPROVE` (two spaces) is accepted because the value is stripped. The ticket says "one space after the colon".
- Implementer-6's entry for the tech-lead NEEDS_HUMAN_REVIEW + `pr:` statement of `test_allowed_shapes` is muddled. Its working break is V5 (`pr` not repeatable), which fails that statement through a KeyError, so `ok()` sees exit 1. The rejected alternative ("`pr:` only on OPENED") would plainly fail it as well. I accepted the entry.

## Coverage

- Files reviewed at the tip: `scripts/verdict.py` (full), `tests/acceptance/test_verdict.py` (full), `scripts/allow.sh`, `commands/init.md`, `commands/upgrade.md`, `CHANGELOG.md`.
- Mutation-record check: `ENG-151-implementer-1.md` and `-6.md`. There are no acceptance-test reports for this ticket.
- The test diff since `980135c` only adds rows and reason assertions; no test was weakened.
- Lint: `commands.lint` ran clean (bash -n, py_compile, shellcheck).
- REPO.md Review checklist: Every diff and Scripts were applied. No REPO.md field or state format changed. The allow-list readers were updated.
- UI inspection: not applicable (no UI, and `commands.preview` is empty).
- LSP was not available.
- Not run: acceptance tests and mutations. I ran one hand-written fixture through `scripts/verdict.py` to confirm finding 1.
