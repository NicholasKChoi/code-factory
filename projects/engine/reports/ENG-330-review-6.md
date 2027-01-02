# ENG-330 review 6

- Branch: eng-330-trust-rule-issue-readers, tip d66c60ecd57ab20dc42676e54c80f0e02228160f
- Base: origin/main (880eafd5). First review, full diff (`git diff origin/main...HEAD`, 18 files).
- Scratch: review-eng-330-trust-rule-issue-readers (removed after writing).

## Blocking findings

- tests/acceptance/test_trust.py:109 - test - The name of `test_a_failing_listing_raises` makes one claim, "a failing listing raises". The implementer's Mutation checks have item rows for :109 and :111 but no `claim tests/acceptance/test_trust.py:109 ...` row. Every other added test has claim rows for its name. - The review contract blocks on a name claim with no claim row, the same as on a missing item row. - Direction: add the claim row to the Mutation checks in the next implementer report: `| claim tests/acceptance/test_trust.py:109 a failing listing raises | T listing GhError swallowed (found = []) | tests/acceptance/test_trust.py:111 |`. Run that break again if the code or the test changes. No code change is needed.

## Acceptance criteria

1. pass - `test_trust.py:39` has one row per C1 rule. The `a member who can read` row (:50) fails if the association tag alone trusts a user. The owner and bot rows assert `paths() == []` (:63), so a permission call from either fails the test.
2. pass - Covered by :65-75 (failed, formless, not-a-string, and not-an-object answers; `failed` goes 0 to 1; a second ask makes no second call) and by :77-82 (a passed deadline gives untrusted with `failed` 1, and no exception). `_can_write` catches GhError, and `ghapi._read` raises GhError for a passed deadline.
3. pass - :84-91: m, m, k, m gives exactly two calls, and a new object makes a fresh call.
4. pass - :100-111: order [9, 6, 5], 2 left out (the PR is excluded before counting), and `code=1` raises GhError.
5. pass - CommandTest covers exits 0, 3 (untrusted, member-read, PR, closed), 1 (gh 404 and empty REPO.md repo, no gh call), usage 2 (8 rows), and `check` rows including a failed lookup. `main` matches the header.
6. pass - `test_discovery.py:177`: stdout `[12, 15]`, the stderr line with k=3, and stderr `""` when nothing is left out.
7. pass - `test_discovery.py:166` (untrusted and member-read not due; member-write and owner due). The existing `test_standalone_not_early_for_an_older_issue_or_failing_gh` still covers the gh failure. `new_issue` uses `open_issues(d, 30)[0]`.
8. pass - `test_brief.py:104`: a COLLABORATOR with `read` is not listed, and the count "2 opened by people without write access" appears. `issues_part` uses the second value of `open_trusted_issues`.
9. pass - `test_issues_that_stop` gains rows for MEMBER `read` and MEMBER with a failed lookup, and `test_an_issue_by_a_member_who_can_write_is_not_stopped` proceeds (exit 10, not 3).
10. pass - No `WRITERS` is left in scripts/ (grep, plus py_compile in lint). The brief and start-pass tests import both scripts and run them.
11. pass - `test_run_pass.py:581` reads the built prompt lines: exactly one line names the gate, and no line holds `gh api` or `gh issue`.
12. pass - I read the three statements together. `agents/discovery.md` reads only through `trust.py issue` and skips exit 3. `commands/plan.md` step 1 reads only through `locate.py` and then `trust.py issue`, and stops on exit 3 or any other exit. The run-pass item line reads only through `trust.py issue` and leaves the issue out on exit 3. `pipelines/discovery.md` agrees in all three places. A grep of agents/, commands/, pipelines/, and references/ finds no other issue-text reader.
13. pass - `PagesTest` covers 150 objects over two pages with the exact call paths, and GhError for a dict, a mixed list, and a string. The diff only adds to `test_ghapi.py`, so no existing assertion changed.
14. pass - I ran `commands.lint` at the tip: py_compile clean, `test_allow_coverage.py` 20 OK, `test_load_budget.py` 9 OK, migration-check clean.
15. pass - See Invariants.

## Invariants touched

- Rules agree across agents: holds (criterion 12). The trust rule is stated the same way in agents/discovery.md, commands/plan.md, pipelines/discovery.md, and the run-pass prompt. Skipping versus stopping follows the ticket.
- Merging stays gated: holds. No PR create, ready, or merge call was added.
- Plugin paths stay portable: holds. Both prompts use `${CLAUDE_PLUGIN_ROOT}/scripts/...`. run-pass.py is a script and resolves `PLUGIN_ROOT` at runtime, as it already does for `--plugin-dir`.
- State upgrades are never skipped: not touched (no REPO.md field, state format, or layout change).

## Contract checks

- spec-checklist: names match design M8 C1 and its Callers table. `Trust(repo, deadline=None)` takes an optional extra deadline, which the fail-closed rule implies. Nothing Out of scope was done (`pr-comments.py`, `retro.md`, and `init.md` were not touched). No open question was answered with an invented constant.
- Pre-existing test edits match the rules the implementer names. `test_issues_that_stop` keeps its messages and gains rows. The brief and discovery helpers keep every expected value. `stub_issues` keeps its signature and produces issues the owner opened.
- `mutation-items.py check` over origin/main with implementer-5: exit 0, no lines (item rows present, hash current). I read each claim row: each failing line is the assertion that checks its claim. The start-pass rows fail at the `start` helper's exit-code assertion, which the test calls for that claim. The one gap is above.
- Doc claims: I checked each one against the code. The trust.py header matches `Trust`, `_can_write`, `open_trusted_issues`, `issue`, and `main`. The ghapi Contract line matches `_pages`. The discovery.py header and docstrings match `open_issues`, `uncovered`, and `new_issue`. The pipelines/discovery.md sentences match, and so does the run-pass line. The existing headers in brief.py:21 and start-pass.py:22 are now accurate.

## Bot reconciliation

- REPO.md has no `reviewBot` block, so no bot ran.

## Non-blocking notes

- `ghapi.list_open_issues` now has no production callers, only its tests (the implementer noted this). It could go to BACKLOG.md for removal.
- The `uncovered` stderr count `<k>` counts every open issue that is not trusted. That includes issues below `<above>`, issues already named, and fail-closed lookups (for example a gh timeout on the permission call), which the message calls "without write access". This follows design C1's "the count left out", and the implementer stated the choice and pinned it in a test.
- agents/discovery.md's watermark rule is unchanged, as the ticket asks. It counts "every listed issue reported or named as not work", so a listed issue that `trust.py issue` then refuses (closed between the two calls) fits neither case. This is a narrow race and the outcome is harmless: the watermark may not advance past it for one run.
- run-pass.py:2091 wraps the plugin path in `shlex.quote`. A plugin root that needs quoting would render as `'...'` and no longer match the `Bash(python3 <scripts>/trust.py *)` allow rule. No real install path needs quoting today.

## Coverage

- Reviewed: every file in the diff. scripts/trust.py, ghapi.py, discovery.py, brief.py, start-pass.py, run-pass.py (the `_ticket_inputs` item branch and the `extra` build site; no other reader of `x['repo']`), allow.py. agents/discovery.md (the whole standalone section and Report), commands/plan.md (whole file), pipelines/discovery.md. tests/acceptance/ghstub.py, test_trust.py, test_ghapi.py, test_discovery.py, test_brief.py, test_start_pass.py, test_run_pass.py, test_allow.py.
- Callers: I grepped scripts/ and bot/ for `uncovered`, `open_issues(`, and `list_open_issues`. No other script parses `uncovered`'s stderr. The plugin-dir copy tests add `trust.py` and `link.py`; no other copy-list test copies a script that now imports trust.
- REPO.md Review checklist: Every diff steps applied (no REPO.md field change, plugin paths, rule consistency). Engine prompts: plan.md gets `$FACTORY_DIR` from `locate.py`, the discovery agent already gets `FACTORY_DIR`, and headless passes need no dialog because the BASE allow rule covers `trust`. Scripts: the usage header matches the parsing and exit codes, and the diff has no git or destructive steps. Bot and Hook sections are not touched.
- UI inspection: not run. The diff has no browser UI and `commands.preview` is empty.
- No acceptance tests were run (the role forbids it). I judged the tests by reading them and from the implementer's record.

## Required fixes

- [ ] tests/acceptance/test_trust.py:109 - Add the missing claim row to the Mutation checks of the next implementer report: `| claim tests/acceptance/test_trust.py:109 a failing listing raises | T listing GhError swallowed (found = []) | tests/acceptance/test_trust.py:111 |`. The break must be recorded as failing on :111 at the tip under review. No code change.

## Verdict
verdict: REQUEST_CHANGES
tip: d66c60ecd57ab20dc42676e54c80f0e02228160f
text-only: no
