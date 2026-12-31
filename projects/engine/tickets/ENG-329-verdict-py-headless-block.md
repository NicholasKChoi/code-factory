# ENG-329: Accept a trailing verdict block that has no `## Verdict` heading

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (adjacent: `references/common.md` states the block grammar `scripts/verdict.py` parses; both change together); Merging stays gated (`scripts/**` matches `scripts/verdict.py`; the parser opens, un-drafts, and merges nothing, and every word and cross-field rule applies to a headless block as to a headed one); Plugin paths stay portable (`commands/manage.md` is named in Scope as unchanged; no plugin path is added)
- **Unverified assumptions**: none
- **LOC estimate**: 25 (`scripts/verdict.py`: the no-heading branch of `parse_text`, a field on `Verdict`, the warning in `main`; header, `references/common.md`, and tests excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #301

## Context

Gate reports, mostly re-spec ticket reports and delta reviews, sometimes end with a correct verdict block but no `## Verdict` heading. `parse_text` in `scripts/verdict.py` finds no heading and raises `no ## Verdict heading` without looking at the last lines, so the manager or driver spends a continue or a rerun on work that is already done.

### Cause

`parse_text` locates the block only by the `## Verdict` heading line. This is the grammar the module header states, and `tests/acceptance/test_verdict.py` covers only a report with no block at all, so no test had a headless block.

Docs: `references/common.md` Verdict block

## Scope

`scripts/verdict.py`:

- `parse_text`: when no `## Verdict` heading exists outside fences, the candidate block is the report's last run of contiguous non-blank lines (trailing blank lines ignored). It is taken as the block when none of its lines is fenced or inside a fence, its first line is `verdict: <WORD>`, and every line is `<key>: <value>`. The candidate then gets every rule a headed block gets (words, repeated keys, the `## Required fixes` and `## Spec gaps` section rules, `## Mutation checks`, `RULES`). Sections end where the block starts.
- A report with no heading that does not parse this way, whether there is no candidate or the candidate breaks a rule, raises exactly `no ## Verdict heading`, as at the base. `commands/manage.md` (Rules) continues the agent on that reason and reruns on any other, so a new reason here would turn a continue into a rerun.
- A headless block that parses is reported by the CLI: exit 0, the usual stdout, and `verdict.py: warning: block has no ## Verdict heading` on stderr. A headed report prints nothing on stderr. `parse` and `parse_text` print nothing (`run-pass.py`, `rework.py`, `gate.py`, `babysit.py`, `rebases.py` call them as a library and need no edit).
- Module header: the Block grammar, and the CLI success and Unparsed paragraphs, become untrue or incomplete as written.

`references/common.md`, Verdict block: the bullet "The block is the report's last lines: `## Verdict`, ..." says that the parser also accepts, with a warning, a report that omits the heading when its last contiguous non-blank lines are the block. Agents are still told to write the heading. The `no ## Verdict heading` sentence there stays true, as do `commands/manage.md` and each agent's Report section.

`tests/acceptance/test_verdict.py`: rows for the cases in the criteria. The search of `tests/acceptance/` found no existing test whose expected result changes: the reports meant to be unparsed (`test_verdict.py`, `test_rework.py` `test_unparsed_report`, `test_gate.py`, `test_run_pass.py` `test_rerun_missing_and_unparsed`) have no headless block, and those in `test_babysit.py` and `test_rebases.py` carry the heading. A test that does depend on the change gets the new expected value only if it tests this behavior; otherwise its report is changed so it stays unparsed.

**Out of scope:** any change to the agent prompts' instruction to write the heading; routing in `commands/manage.md` or the scripts that call `parse`; a block followed by further text; a report that has a `## Verdict` heading and a broken block; bad values in a block (such as `risk: unchanged`), which stay unparsed.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] A regression test in `tests/acceptance/test_verdict.py`, failing at the base, runs the CLI on a report whose last paragraph is a valid block with no `## Verdict` heading (with and without trailing blank lines): exit 0, the same stdout as the same report with the heading, and the headless warning on stderr. The same report with the heading leaves stderr empty.
- [ ] A headless `REQUEST_CHANGES` report with a `## Required fixes` section, a blank line, then the block parses, and the fix items hold no block line.
- [ ] A headless block gets the headed block's rules and is never taken from the wrong place. Each of these exits 3 with empty stdout and the reason `no ## Verdict heading`: a `verdict:` line followed by prose in the last paragraph; the block followed by a further paragraph of prose; a block inside an unclosed fence; a block with a word outside the agent's set; a block that fails a cross-field rule (for example review `APPROVE` with no `tip`). Tests cover each, and the fence, word, and rule cases each fail if the fallback skips that check.
- [ ] `references/common.md` Verdict block and the `scripts/verdict.py` header state the accepted headless form and the warning, and match what the script does (review reads both against the code).
- [ ] `python3 -m unittest discover -s tests/acceptance` passes, including `test_load_budget.py` and `test_allow_coverage.py`.
- [ ] No INVARIANTS.md regressions

## Open questions

none
