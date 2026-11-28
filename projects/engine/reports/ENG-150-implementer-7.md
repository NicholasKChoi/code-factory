# ENG-150 implementer report 7

- Ticket: ENG-150 (Feature, high risk, prose only)
- Branch: eng-150-gate-verdict-block, tip ca85b97a920f7ff63f3e5133529fbb2a55bf9293, base origin/main e385c63
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-150-gate-verdict-block (new; no pre-call record or own-commit check needed)

## Pre-work check (hotspot criterion)

Every hotspot case is in `tests/acceptance/test_verdict.py` `RulesTest.test_broken_rules_name_the_rule` at the base:
- REQUEST_CHANGES without `text-only` (`rc()`, "text-only"); `text-only: yes` with a non-`(text)` item (`rc("text-only: yes\n")`, "(text)")
- IMPL_DEFECT with no fixes (acceptance-test, "Required fixes"); REQUEST_CHANGES with no fixes (`rc(..., fixes="")`)
- NEEDS_SPEC with no gaps (review, tech-lead, spec-gate rows); SPEC_GAP with no gaps
- Spec gaps on another word: IMPL_DEFECT acceptance-test and NEEDS_HUMAN_REVIEW tech-lead rows
- suite impl-defect `fail:` with no group ("groups"); a group for another task (`### ENG-2` with `ENG-1 environmental`)
- malformed `pr:` ("pr value" rows)
- implementer `bounced` and docs `bounced` without `reason`

I found no disagreement between a Scope line and the `verdict.py` header.

## Files touched

- references/common.md: new `### Verdict block` subsection in Reports (the block rules, unparsed, Required fixes, Spec gaps, the self-check); the "reads the full report only when it needs more" sentence is corrected.
- agents/spec-gate.md: Report back now uses `## Spec gaps` lines tagged `[owner]`/`[mechanical]`, plus the verdict block (`gaps:`) and the self-check; Check item 6 now says `[owner]` gap.
- agents/ticket.md: Report back now ends with the WRITTEN/NEEDS_DESIGN block (`ticket:`, `risk:`, `questions:`) and the self-check; Re-spec step 2 now says `[mechanical]` / untagged.
- agents/implementer.md, agents/docs.md: the `Status for the manager` line is replaced by the verdict block (`tip:`, `reason:`) and the self-check.
- agents/review.md: REQUEST CHANGES becomes REQUEST_CHANGES in 4 places (description, Contract, Bar, Verdicts); added the NEEDS_SPEC precedence rule under Verdicts; Report back has `## Required fixes`, `## Spec gaps`, and the block (`tip:`, `text-only:`), plus the self-check.
- agents/acceptance-test.md: the no-harness stop writes a report with `verdict: SKIPPED`; Report back has Required fixes, Spec gaps, the block (`tip:`), and the self-check.
- agents/suite.md: Report back has `### <task id>` grouped Required fixes and the block (`sha:`, `fail:`, `environment:`), plus the self-check.
- agents/tech-lead.md: NEEDS HUMAN REVIEW becomes NEEDS_HUMAN_REVIEW (Load step 3, the producer note, Blockers found, step 3); hotspots are now `## Spec gaps` lines (and stay in the report text when blockers are present too); the empty-stack stop gives EMPTY, the stack check NOT_LINEAR, and a failed `pr.sh create` NEEDS_HUMAN_REVIEW; Report back has the block (`pr:` lines) and the self-check.
- commands/manage.md: Files paragraph, Run log example, Owner answers, Gate order table, Rework in place step 1 and Text-only, Re-spec route, Risk and model choice ticket row, Mode drive Human-stop, Batch gate steps 3 and 4, Rules missing-output bullet.
- pipelines/standalone.md: the Sibling paths bullet and the NEEDS_DESIGN paragraph.
- CHANGELOG.md: one Unreleased entry.

## Statements changed (Scope items 3, 4, 5)

Scope 3, renames:
- agents/review.md: frontmatter description, Contract section (pre-existing tests paragraph), Bar (setup that cannot fail), Verdicts.
- agents/tech-lead.md: Load step 3, the non-blocking-note paragraph, Blockers found (both paragraphs), step 3 non-fast-forward stop.
- commands/manage.md: Run log example line, Gate order table review row, Mode `drive` Human-stop.

Scope 4, gap tags:
- agents/spec-gate.md: Report back Gaps bullet (now the `## Spec gaps` bullet), Check item 6.
- agents/ticket.md: Re-spec mode step 2.
- commands/manage.md: Owner answers (Affects one ticket), Re-spec route ("Gaps tagged `[owner]`"), Risk and model choice table ticket row.

Scope 5, the manager reads the block:
- Files: the paragraph now routes the eight gate agents by the `## Verdict` block, and every other agent by its summary.
- Gate order table: spec check READY / NEEDS_SPEC (`[owner]` tags); implementer words with `tip:`/`reason:`; review APPROVE / REQUEST_CHANGES (`text-only: yes`) / NEEDS_SPEC / BLOCKER; acceptance-test PASS / IMPL_DEFECT / SPEC_GAP / BLOCKER.
- Re-spec route: `verdict: NEEDS_SPEC`, `verdict: SPEC_GAP`, a suite `fail:` spec-gap line, and implementer `verdict: needs_spec`.
- Batch gate step 3: the suite routes on `verdict:` and each `fail:` line, with `environment: mismatch` going under Needs you.
- Batch gate step 4: the word and the PR heads come from `pr:` lines; pushed branches and body state come from the report text above the block; routes for OPENED, NEEDS_HUMAN_REVIEW (before push / after non-fast-forward, `update` `pr:` lines), NEEDS_SPEC (`## Spec gaps`), NOT_LINEAR, EMPTY.
- Mode drive Human-stop: tech-lead `verdict: NEEDS_HUMAN_REVIEW`.
- Owner answers: `next.sh gaps` path gives the spec-gate report's `## Spec gaps`.
- Rework in place step 1: copies the `## Required fixes` items verbatim for review, acceptance-test, and suite (a suite FAIL copies only that task's group, without the heading) and applies the `criterion:` lines tagged `(rework N)`; the other gates build the checklist as today. The Text-only bullet names review's `text-only: yes`.
- Rules: unparsed means a `verdict.py` exit 3, for the eight agents only, and is rerun once. An exit 2 or a failed call goes under Needs you. Every other agent keeps the missing-output rule.

## Tests

- No tests were added (prose only, CLAUDE.md). No mutation checks: no test was added or changed.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 113 run, OK, 36 skipped (discord.py is not installed locally).
- I did not run `commands.acceptance` (the whole suite belongs to acceptance-test). No acceptance spec was added or edited.
- Spot check outside the checkout (/tmp scratch, since removed): I wrote four reports following the new prose and ran `verdict.py` on each; all exited 0. They were: review REQUEST_CHANGES with `text-only: yes`, one `(text)` item and a `criterion: 2:` line; suite FAIL with an ENG-1 stale-test group and ENG-2 environmental with no group; tech-lead NEEDS_HUMAN_REVIEW with one `update` `pr:` line; acceptance-test SPEC_GAP with one `[owner]` gap.
- No pre-existing test was edited.

## Codegen, build, lint

- codegen and build are not set.
- lint (`commands.lint`) exit 0.
- `git diff --stat origin/main` shows only the 12 files above, with no tool side effects.

## Doc claims

- common.md: "the header of `${CLAUDE_PLUGIN_ROOT}/scripts/verdict.py` states them". True per the `scripts/verdict.py` docstring "Cross-field rules".
- common.md: the unparsed cases, the "at most once except `pr:`/`fail:`" rule, the Required fixes placement ("last `##` section before `## Verdict`"), the indented continuation lines, and the `criterion: <n>:` / `criterion: new:` forms all match `scripts/verdict.py` grammar (REPEATABLE, FIX_START, CRITERION, the "last `##` heading before `## Verdict`" rule).
- common.md: "A report holds `## Required fixes` or `## Spec gaps`, never both." The rule is from the ticket. verdict.py enforces it for each word that requires a section (Spec gaps only with NEEDS_SPEC/SPEC_GAP; fixes are required only with REQUEST_CHANGES/IMPL_DEFECT/FAIL).
- common.md, Exit 2 = "wrong argument count or unknown agent" (verdict.py header).
- review.md: "`text-only: yes|no` on REQUEST_CHANGES only". True per verdict.py "`text-only` only with REQUEST_CHANGES".
- review.md: "a BLOCKER that stopped before reviewing may omit it". True per verdict.py (only APPROVE, REQUEST_CHANGES, NEEDS_SPEC need `tip`).
- acceptance-test.md: `tip:` on PASS and IMPL_DEFECT, matching verdict.py.
- suite.md: `environment:` on PASS and FAIL, and on BLOCKER only when checked, matching verdict.py. "Spec-gap and environmental tasks get no group." True per verdict.py (groups are exactly the stale-test/impl-defect ids).
- tech-lead.md: "`## Spec gaps`, which only a NEEDS_SPEC report holds". True for tech-lead per verdict.py's Spec-gaps rule. `pr:` on any word matches verdict.py.
- spec-gate.md: the `gaps:` counts must equal the section's counts, per verdict.py "key `gaps` equal to `<n> owner=<k> mechanical=<m>` of the section".
- graph.sh accepts a copied `- [ ]` item: `scripts/graph.sh` header line 11 and the refusal message.

## Invariant check

- Rules agree across agents: I grepped `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, and `README.md`. The old verdict names are gone (`git grep` rc=1). Each of the eight agents points at the common.md self-check with its own name (8 hits). No other agent asks for the block. The missing-report rule is stated only in manage.md Rules and common.md, and both include the unparsed case.
- Merging stays gated: no step opens, un-drafts, or merges a PR.
- Plugin paths stay portable: every new path is `${CLAUDE_PLUGIN_ROOT}/scripts/verdict.py`.

## Judgment calls for review

- manage.md Batch gate step 4: `verdict: EMPTY` had no route at the base (tech-lead only "stop and say so"). I routed it as a human-stop (tasks stay `tested`, cause under Needs you), like the other no-push stops. Scope 5 asks each route to name its word.
- manage.md Re-spec route now lists the suite's `fail: ... spec-gap` line. Batch gate step 3 already sent it to `needs_spec`, so no transition changed.
- standalone.md: the NEEDS_DESIGN paragraph now reads the word, so a ticket agent's overlap report (which the ticket gives NEEDS_DESIGN) also takes the "no row, triage recommending milestone" route.
- The self-check call is written as the ticket gives it, unquoted: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/verdict.py`. manage.md Plugin script calls shows the quoted form. The allow rule `Bash(python3 $scripts/verdict.py *)` uses the resolved path, so both forms should match. This is covered by the existing Unverified assumption.

## Unverified assumptions added

None. The headless allow-rule assumption is already listed.

## Out-of-scope findings

- CHANGELOG.md `## Unreleased` has the `verdict.py` entry twice, and the `question-bot.sh start --only` entry twice. Both verdict.py copies end "Nothing calls it yet (M4)", which `scripts/run-pass.py` (already on main) and now the agents make untrue.
- agents/suite.md: `verdict.py` lets each task id appear in one `fail:` line only, but suite.md gives no rule for a task whose failures fall into different classes (for example one stale-test and one environmental). A suite in that case has to pick a class with no rule to follow. This needs a spec decision.
- On merge (for the manager): CONTEXT.md Key surfaces, the verdict-words line, is to be replaced as the ticket's On merge says.

## Verdict
verdict: needs_review
tip: ca85b97a920f7ff63f3e5133529fbb2a55bf9293
