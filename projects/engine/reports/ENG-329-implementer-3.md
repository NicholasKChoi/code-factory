# ENG-329 implementer

- Ticket: ENG-329
- Branch: `eng-329-verdict-py-headless-block`
- Tip: `068a108bc0d0ca93f2193970dc9fbd6d41a70b5b` (one commit, not pushed)
- Checkout: `/home/user/code-factory/.claude/code-factory/worktrees/eng-329-verdict-py-headless-block`
- The task checkout was reused. It had no `origin/<branch>` ref, so the own-commit check does not apply.

## Files touched

- `scripts/verdict.py`: `parse_text` falls back to the last paragraph when there is no heading; the block parse moved to `parse_block` (two callers); `Verdict.headless`; warning in `main`; header.
- `references/common.md`: the Verdict block bullet states the headless form and the warning.
- `tests/acceptance/test_verdict.py`: new `HeadlessTest`.

No pre-existing test was edited.

## Tests

- `python3 -m unittest discover -s tests/acceptance -p test_verdict.py`: 32 passed.
- `commands.unit` (`bot/tests`): 163 run, OK, 67 skipped (`discord.py` is a listed tooling gap).
- `test-parallel.py` on `test_verdict test_babysit test_gate test_rebases test_rework test_run_pass test_start_pass test_mutation_items_check test_simplify_proof`: 7 of 9 modules passed. Three tests failed, and all three also fail at base `3d08a86` in a scratch checkout:
  - `test_run_pass.BatchGateTest.test_checkpoint_write_fails` (the sandbox runs as root; I did not confirm that is the cause).
  - `test_run_pass.BatchGateTest.test_ci_timeout_kills_gh` (cause not determined).
  - `test_simplify_proof.HeaderTest.test_docstring_is_the_archived_sh_header_with_the_name_changed` (`git archive` of an old commit exits 128; the clone is shallow).
- The whole acceptance suite (criterion 5) was not run: the implementer role runs only single files. CI runs it. `test_load_budget.py` (8 passed) and `test_allow_coverage.py` (20 passed) pass.

Invariants the new tests encode: a headless block parses to the same stdout as a headed one and warns; a headed report has empty stderr; sections end where the headless block starts; a headless report that fails any check reports exactly `no ## Verdict heading`.

## Regression at base

- Test: `tests/acceptance/test_verdict.py` `HeadlessTest.test_headless_block_parses_like_a_headed_one_and_warns`
- Base: `3d08a8670e8fe67bf8d8a90ba8194ef410e2f49f`, scratch `regress-ENG-329` (removed)
- Command: `python3 -m unittest discover -s tests/acceptance -p test_verdict.py`
- Failed assertion: `self.assertEqual(r.returncode, 0, r.stderr)`, `3 != 0 : verdict.py: unparsed: no ## Verdict heading`, for all three tails. `test_sections_end_where_the_headless_block_starts` failed the same way.

## Mutation checks

at 068a108bc0d0ca93f2193970dc9fbd6d41a70b5b 674879bc43f9a190

The breaks ran in the `mutate-ENG-329` scratch (removed), each reset with `git checkout` and `git diff --exit-code`. No provisioning was needed (stdlib only). `tree-record.py` on the task checkout before and after printed the same output: an empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. Breaks are in `scripts/verdict.py`.

| item | break | failing assertion |
|---|---|---|
| tests/acceptance/test_verdict.py:172 | scripts/verdict.py:545 drop the warning print | tests/acceptance/test_verdict.py:180 |
| claim tests/acceptance/test_verdict.py:172 "parses like a headed one" | scripts/verdict.py:297 clear `v.pairs` on the headless result | tests/acceptance/test_verdict.py:179 |
| claim tests/acceptance/test_verdict.py:172 "warns" | scripts/verdict.py:545 drop the warning print | tests/acceptance/test_verdict.py:180 |
| tests/acceptance/test_verdict.py:174 | scripts/verdict.py:544 warn on every parsed report | tests/acceptance/test_verdict.py:174 |
| tests/acceptance/test_verdict.py:176 | tail `""`: scripts/verdict.py:294 take the fallback only when a trailing blank line exists | tests/acceptance/test_verdict.py:178 |
| tests/acceptance/test_verdict.py:176 | tail `"\n\n"`: scripts/verdict.py:289 do not skip trailing blank lines | tests/acceptance/test_verdict.py:178 |
| tests/acceptance/test_verdict.py:176 | tail `"  \n"`: scripts/verdict.py:289 skip only empty lines, not whitespace-only ones | tests/acceptance/test_verdict.py:178 |
| tests/acceptance/test_verdict.py:178 | scripts/verdict.py:294 remove the fallback (base behavior) | tests/acceptance/test_verdict.py:178 |
| tests/acceptance/test_verdict.py:179 | scripts/verdict.py:297 clear `v.pairs` on the headless result | tests/acceptance/test_verdict.py:179 |
| tests/acceptance/test_verdict.py:180 | scripts/verdict.py:545 drop the warning print | tests/acceptance/test_verdict.py:180 |
| tests/acceptance/test_verdict.py:182 | scripts/verdict.py:296 end sections at the end of the file | tests/acceptance/test_verdict.py:185 |
| claim tests/acceptance/test_verdict.py:182 "sections end where the headless block starts" | scripts/verdict.py:296 end sections at the end of the file | tests/acceptance/test_verdict.py:185 |
| tests/acceptance/test_verdict.py:185 | scripts/verdict.py:296 end sections at the end of the file | tests/acceptance/test_verdict.py:185 |
| tests/acceptance/test_verdict.py:186 | scripts/verdict.py:215 keep trailing blank lines in an item's text | tests/acceptance/test_verdict.py:186 |
| tests/acceptance/test_verdict.py:188 | scripts/verdict.py:299 re-raise the headless block's own reason | tests/acceptance/test_verdict.py:205 |
| claim tests/acceptance/test_verdict.py:188 "does not parse reports the missing heading" | scripts/verdict.py:299 re-raise the headless block's own reason | tests/acceptance/test_verdict.py:205 |
| tests/acceptance/test_verdict.py:204 | prose in the last paragraph: scripts/verdict.py:313 skip non-key lines | tests/acceptance/test_verdict.py:205 |
| tests/acceptance/test_verdict.py:204 | a further paragraph: scripts/verdict.py:294 alternative, take the paragraph at the last `verdict:` line and ignore what follows | tests/acceptance/test_verdict.py:205 |
| tests/acceptance/test_verdict.py:204 | unclosed fence: scripts/verdict.py:294 drop the fence check | tests/acceptance/test_verdict.py:205 |
| tests/acceptance/test_verdict.py:204 | verdict not first: scripts/verdict.py:316 alternative, accept keys ahead of the `verdict:` line | tests/acceptance/test_verdict.py:205 |
| tests/acceptance/test_verdict.py:204 | word outside the set: scripts/verdict.py:318 skip the word check when headless | tests/acceptance/test_verdict.py:205 |
| tests/acceptance/test_verdict.py:204 | repeated key: scripts/verdict.py:325 skip the repeat check when headless | tests/acceptance/test_verdict.py:205 |
| tests/acceptance/test_verdict.py:204 | cross-field rule: scripts/verdict.py:360 skip `check_rules` when headless | tests/acceptance/test_verdict.py:205 |
| tests/acceptance/test_verdict.py:204 | fixes not the last section: scripts/verdict.py:344 skip that check when headless | tests/acceptance/test_verdict.py:205 |
| tests/acceptance/test_verdict.py:204 | gaps under another word: scripts/verdict.py:529 drop the Spec gaps word rule | tests/acceptance/test_verdict.py:205 |
| tests/acceptance/test_verdict.py:204 | empty mutation cell: scripts/verdict.py:355 collect no mutation rows when headless | tests/acceptance/test_verdict.py:205 |
| tests/acceptance/test_verdict.py:205 | scripts/verdict.py:299 re-raise the headless block's own reason | tests/acceptance/test_verdict.py:205 |

## Doc claims

- `scripts/verdict.py` header: "Headless block: with no `## Verdict` heading, the last run of non-blank lines (trailing blank lines ignored) is taken as the block when none of its lines is fenced or inside a fence, its first line is `verdict: <WORD>` and the report passes every other rule here with that run as the block; otherwise the reason is `no ## Verdict heading`. "Before `## Verdict`" below then means before the block." True by `parse_text` (fallback loop, `fenced[start:end]`, `parse_block(..., start, start, ...)`, the final raise).
- `scripts/verdict.py` header: "A headless block that parses also writes `verdict.py: warning: block has no ## Verdict heading` to stderr. parse and parse_text print nothing." True by `main` (`if v.headless`); `parse` and `parse_text` contain no print.
- `references/common.md`: "Always write the heading; the parser also accepts, with a warning, a report that omits it when its last contiguous non-blank lines are the block." True by `parse_text` and `main`.
- `parse_block` docstring: "Parses the block from line `first`; the sections before it end at line `vi`." True by `parse_block` (`lines[first:]`, `i < vi`).
- Comment in `parse_text`: "Callers route on this reason, so a broken headless block must not report its own." True by `commands/manage.md` Rules, which continues the agent on `no ## Verdict heading`.

## Checks

- Lint (`commands.lint`, run as written): passed; `shellcheck` is absent and was skipped with its note. Migration check passed.
- Build and codegen: not set.
- `git diff --stat origin/main`: the three files above only.

## Invariant check

- Rules agree across agents: `references/common.md` and `scripts/verdict.py` changed together. `commands/manage.md` and the agents' Report sections still tell agents to write the heading.
- Merging stays gated: the parser opens, un-drafts and merges nothing; a headless block gets every rule a headed block gets.
- Plugin paths stay portable: no plugin path added.

## Unverified assumptions

None added.

## Out-of-scope findings

- `tests/acceptance/test_run_pass.py` `test_checkpoint_write_fails` and `test_ci_timeout_kills_gh` fail in this sandbox (root, Python 3.13) at base `3d08a86`.
- `tests/acceptance/test_simplify_proof.py` `HeaderTest` fails in a shallow clone at base `3d08a86` (`git archive` of `f04bd5d` exits 128), and task checkouts here are shallow.

## Verdict
verdict: needs_review
tip: 068a108bc0d0ca93f2193970dc9fbd6d41a70b5b
