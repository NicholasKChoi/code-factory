# ENG-150 review 12

- Branch: eng-150-gate-verdict-block, reviewed tip 5035c4b61b771a5fe647f2f71792e85c4f9f8eb0, base origin/main (e385c63)
- Mode: full review. Review 8 (NEEDS_SPEC at ca85b97) was this gate's bounce, and it was a re-spec, not a text-only rework, so delta mode does not apply. I reread the whole `git diff origin/main...HEAD` and checked the ca85b97..5035c4b delta line by line against Re-spec 5.
- Scratch: worktrees/review-eng-150-gate-verdict-block
- UI inspection: not run. There is no browser UI and `commands.preview` is empty.

## Blocking findings

None.

## Acceptance criteria

1. (respec 1) common.md states the block rules once: **pass**. references/common.md:270-314 (`### Verdict block`) covers the last lines, the heading, `verdict:` first, the `pr:`/`fail:` repeatables, single-line values, the unparsed cases (a failed cross-field rule included), that unparsed counts as missing for the eight agents, who writes Required fixes and Spec gaps and where, the item form, suite `###` groups, the `criterion: <n>:` and `criterion: new:` lines, the three tags, and the self-check for exit 0, exit 3, and exit 2 or a failed call. No agent restates a rule differently; each one points at common.md.
2. (respec 1) Each of the eight Report sections gives its own words and keys and points at the self-check under its own name: **pass**. The word sets match the verdict.py WORDS table. There are 8 self-check pointers in total, and no other agent asks for the block.
3. Text-only review scenario: **pass**. review.md Report back gives `text-only: yes` when every finding is `(text)`, and each item carries the replacement text plus the `(text)` mark, which is what verdict.py checks. manage.md routes it from that key in the Gate order table and the Text-only bullet.
4. Acceptance-test with one impl-defect and one spec-gap failure: **pass**. acceptance-test.md: any spec-gap makes the word SPEC_GAP, written with `## Spec gaps`. manage.md Re-spec route sends `verdict: SPEC_GAP` to `needs_spec`.
5. (respec 1) Suite with a stale-test in one task and an environmental failure in another: **pass**.
   - suite.md writes exactly one `fail:` per task and a group only for stale-test and impl-defect tasks. The environmental task gets no group.
   - manage.md Rework step 1 copies only that task's group, without the heading.
6. (respec 5) Mixed-class suite scenario: **pass**.
   - suite.md:57-58 states the class order spec-gap, impl-defect, stale-test, environmental. Each failure keeps its own class in the FAIL list.
   - Task 1 (stale-test plus spec-gap) gets `fail: <first> spec-gap` and no group (suite.md:62-63). Its re-spec findings are all of its failures.
   - Task 2 (impl-defect plus environmental) gets `fail: <second> impl-defect` and a group with the impl-defect item only, none for the environmental failure (suite.md:59-62).
   - manage.md:852-856 (Re-spec route) takes "that task's failures in its failure list, of every class". manage.md:1413-1415 (Batch gate step 3) reworks a stale-test or impl-defect task from its group.
   - This matches verdict.py:385 (one `fail:` per task) and :392 (groups equal the set of stale-test/impl-defect tasks). Under the order, a stale-test or impl-defect task always has at least one item, so its group is never empty, as verdict.py requires.
   - A grep of agents/, commands/, pipelines/, and references/ for `fail:`, `stale-test`, and `environmental` finds only common.md:278 (the key repeats across tasks) and manage.md:1413 (routes each line). Neither gives an order or allows a second line per task.
7. (respec 1) Tech-lead non-fast-forward after one update PR and one new branch: **pass**.
   - tech-lead.md writes a `pr:` line only for a PR and lists the pushed branches with their SHAs and body state above the block.
   - manage.md Batch gate step 4 records the `update` `pr:` head, runs Record origin's tip from the report text, and leaves the new branch `tested`.
8. Standalone ticket over ~400 lines: **pass**. It returns `NEEDS_DESIGN` (ticket.md), and pipelines/standalone.md:49 adds no row for it.
9. (respec 1) Rework in place step 1: **pass**.
   - It copies items verbatim for a review, acceptance-test, or suite bounce (for the suite, only that task's group) and builds the checklist as before for the other gates.
   - `criterion:` lines replace or append an item, tagged `(rework N)`.
   - The copied `- [ ]` items meet graph.sh's unticked-item rule.
10. (respec 1) The Rules rerun applies only to the eight agents, decided by the verdict.py exit: **pass** (manage.md:1790-1797).
11. (respec 1) Old names, gap tags, and the missing-report rule: **pass**.
    - No `REQUEST CHANGES` or `NEEDS HUMAN REVIEW` is left in agents/, commands/, pipelines/, references/, docs/, or README.md (grep).
    - No untagged `owner`/`mechanical` gap mark is left. ticket.md:263 is an open-question mark, which the ticket keeps.
    - Both statements of the missing-report rule (common.md and manage.md Rules) include the unparsed case.
12. (respec 1) The untested hotspots are pinned in test_verdict.py: **pass**.
    - Every named case is a row of `RulesTest.test_broken_rules_name_the_rule` (tests/acceptance/test_verdict.py). Review 8 checked this, and test_verdict.py is not in the diff.
    - implementer-7 and implementer-11 list the changed Scope 3, 4, and 5 statements.
13. (respec 5) Call shape: **pass**.
    - Both verdict.py calls are now `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/verdict.py" ...`: common.md:302 (Self-check) and manage.md:1794 (Rules).
    - That is the shape manage.md:21-24 (Plugin script calls) requires, and it matches the allow rule `Bash(python3 $scripts/verdict.py *)` (scripts/allow.sh:76).
    - A grep finds no other call of verdict.py.
14. Existing tests pass unchanged:
    - `commands.unit`: **pass**. I ran it at the tip: 113 tests, OK, 36 skipped.
    - `commands.acceptance`: **unverified**. Review does not run it; it is acceptance-test's run. No test file is in the diff.
15. CHANGELOG entry: **pass**. I reread the whole ENG-150 entry (CHANGELOG.md:5) against the whole branch diff. Every clause holds, including the new class-order clause.
16. No INVARIANTS regressions: **pass**. No PR open, un-draft, or merge path is added, and every plugin path is `${CLAUDE_PLUGIN_ROOT}/...`.

## Invariants touched

- **Rules agree across agents: holds.** Review 8's call-shape disagreement is fixed. The new class-order rule is stated once (suite.md), and the statements of it in common.md, manage.md Re-spec route, and Batch gate step 3 agree with it. The routes in manage.md match what each agent returns.
- **Merging stays gated: holds.**
- **Plugin paths stay portable: holds.**
- No other invariant's Paths are touched.

## Checklist (REPO.md Review checklist, spec-checklist.md)

- No REPO.md field or section format changes, so no migration is needed.
- `${CLAUDE_PLUGIN_ROOT}` paths: yes.
- Rules-consistency grep: done (criteria 6, 11, 13).
- CHANGELOG `## Unreleased` entry: present.
- Engine prompts:
  - The self-check is run by each agent.
  - The Rules check is run by the manager, which has the report path.
  - Headless use depends on the allow rule, which is the ticket's listed Unverified assumption.
- Key surfaces: the CONTEXT.md line is the ticket's On merge item.
- Scope: no Out of scope item is implemented, and no open question is answered with an invented constant.

## Lint

`commands.lint`: exit 0.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section is skipped.

## Non-blocking notes

- These carry over from review 8 and predate the branch:
  - manage.md Gate order table: there is no route for acceptance-test `SKIPPED`. The manager never launches acceptance-test without a harness, so the word is never reached.
  - manage.md Batch gate step 4: when `pr.sh create` fails, any `pr: ... new` lines for PRs opened lower in the stack have no recording route.
  - manage.md Rules: the manager reruns an unparsed tech-lead report even if tech-lead already pushed.
- CHANGELOG.md:5: the parenthetical "(... grouped under `### <task id>` and each task's one `fail:` line carrying its highest class ..., with `criterion: <n>:` ...)" now packs three facts into one clause. It is accurate but hard to read.

## Out-of-scope findings

- commands/manage.md:814 and :874 call `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py <ticket>` without quotes. That is the same Call-shape mismatch this branch fixed for verdict.py. It predates the branch, and the implementer flagged it too. Candidate BACKLOG item.
- CHANGELOG.md still holds the duplicate `verdict.py` entries ("Nothing calls it yet") that are on main (review 8).

## Coverage

- Reviewed in full: every file in the diff, namely CHANGELOG.md, agents/{acceptance-test,docs,implementer,review,spec-gate,suite,tech-lead,ticket}.md, commands/manage.md, pipelines/standalone.md, and references/common.md.
- Read against: scripts/verdict.py (header and rule_suite), scripts/allow.sh, manage.md Plugin script calls, and implementer reports 7 and 11.
- No test file is in the diff, so no mutation record is required, and none of the implementer's tests needs checking.
- There is no REVIEW.md, no UI, and no LSP use, since the diff is prose only.
- Not run: `commands.acceptance`, which is acceptance-test's gate.

## Verdict
verdict: APPROVE
tip: 5035c4b61b771a5fe647f2f71792e85c4f9f8eb0
