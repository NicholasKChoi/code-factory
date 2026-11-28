# ENG-150 implementer 11 (rework after Re-spec 5)

- Ticket: ENG-150, branch `eng-150-gate-verdict-block`, base `origin/main`
- Tip: 5035c4b61b771a5fe647f2f71792e85c4f9f8eb0 (on top of ca85b97, which stands)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-150-gate-verdict-block
- Own-commit check: skipped. The checkout had no `origin/eng-150-gate-verdict-block` ref before the call (common.md Checkouts, Skips). `checkout.sh task` reused it at ca85b97.

## Files touched (this pass)

- `agents/suite.md` Report back: a new "A task's class" bullet (order spec-gap, impl-defect, stale-test, environmental; each failure keeps its own classification); the Required fixes bullet now covers group items for stale-test and impl-defect failures only, no environmental items, no group for spec-gap or environmental tasks, and a spec-gap task's re-spec findings are all its failures; the `fail:` key is now "exactly one ... per failing task, carrying the task's class (verdict.py rejects a second line for a task)".
- `commands/manage.md` Re-spec route: suite findings are now "that task's failures in its failure list, of every class".
- `commands/manage.md` Rules: the call is now `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/verdict.py" <agent> <report>`, followed by "(Plugin script calls, Call shape)".
- `references/common.md` Reports, Self-check: the call is now `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/verdict.py" <agent> <report path>`, followed by "That is the Call shape `commands/manage.md` Plugin script calls states, the only shape the allow rules match."
- `CHANGELOG.md` Unreleased ENG-150 entry: adds that each suite task's one `fail:` line carries its highest class in the order spec-gap, impl-defect, stale-test, environmental.

## Statements changed (Scope 2 suite and Scope 5 Rules, this pass)

- agents/suite.md, Report back: the class bullet, the Required fixes bullet, and the `fail:` key in the verdict-block bullet.
- commands/manage.md, Re-spec route, first bullet: suite findings.
- commands/manage.md, Rules, missing-output bullet: the verdict.py call.
- references/common.md, Reports, Self-check: the verdict.py call.
The Scope 3, 4, and 5 statements from ca85b97 are unchanged (see ENG-150-implementer-7.md).

## Criterion checks (respec 5)

- Mixed-class suite scenario: suite.md now picks `spec-gap` for task 1 (stale-test plus spec-gap), with no group. It picks `impl-defect` for task 2 (impl-defect plus environmental), with a group that holds the impl-defect item only. The per-failure FAIL list keeps each failure's class. manage.md Batch gate step 3 (unchanged) routes spec-gap to `needs_spec` and impl-defect to rework from the `### <task id>` group. The Re-spec route takes all of task 1's failures as findings. Grep of `agents/ commands/ references/ pipelines/` for `fail:`: the only other suite statements are common.md "Each key appears at most once, except the repeatable `pr:` and `fail:`" (the key repeats across tasks; it states no order and no per-task rule) and manage.md step 3 "route each `fail: <task id> <class>` line" (no order). Neither gives a different order or allows a second line per task. This matches `scripts/verdict.py:385`, "task ... appears in more than one fail: line".
- Call shape: grep for `verdict.py` finds exactly two call statements, common.md Self-check and manage.md Rules. Both are now `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/verdict.py" ...`, which matches manage.md Plugin script calls, Call shape ("`python3` for the `.py` scripts, then `"${CLAUDE_PLUGIN_ROOT}/scripts/<script>"`"). common.md line 281 names the script's header (`${CLAUDE_PLUGIN_ROOT}/scripts/verdict.py`) as a path, not a call.

## Doc claims

- "verdict.py rejects a second line for a task": `scripts/verdict.py:385` (`need(m.group(1) not in seen, ...)`).
- "That is the Call shape `commands/manage.md` Plugin script calls states, the only shape the allow rules match.": manage.md Plugin script calls, Call shape: "The allow rules match only that shape".
- Group contents (items for stale-test/impl-defect failures only, no group for spec-gap/environmental tasks): `scripts/verdict.py:392` (groups must equal the set of stale-test/impl-defect `fail:` tasks). verdict.py does not check which failures inside a group get items. That part is the ticket's rule, stated in prose only.

## Tests

- Prose-only change. No tests were added or edited, so no mutation checks and no mutate scratch were needed (CLAUDE.md bans wording tests).
- lint (`commands.lint`, with shellcheck present): pass.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 113 ran, OK (36 skipped, discord.py not installed locally).
- `commands.acceptance` was not run: that run belongs to acceptance-test. No spec file was touched.
- codegen and build are not set.

## Pre-existing tests edited

None.

## Invariant check

- Rules agree across agents: the class order and the call shape are each stated once, and every other statement agrees (above).
- Merging stays gated: no PR open, un-draft, or merge path was added.
- Plugin paths stay portable: only `${CLAUDE_PLUGIN_ROOT}/...` is used.

## Unverified assumptions added

None.

## Out-of-scope findings

- `commands/manage.md` Re-spec route still writes `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py <ticket>` without quotes, which is the same Call-shape mismatch this pass fixed for verdict.py. It predates this ticket and is out of scope. Suggested BACKLOG item.

## Status

needs_review

## Verdict
verdict: needs_review
tip: 5035c4b61b771a5fe647f2f71792e85c4f9f8eb0
