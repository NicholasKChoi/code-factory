# ENG-243 review 5

- Branch `eng-243-babysitter-stop-wording`, tip 1a4775e6821fbd7ee2fcd04c50423bc105607447 (one commit), base `origin/main` 17e2380b17b25d7167fcf24ac445afc6a99e2da4. Full review, not delta mode.
- Type Bug, prose only. Diff: `commands/manage.md` Mode `babysit` (one bullet edited, one added) and `agents/babysitter.md` (`description`, Report back).

## Blocking findings

None.

## Acceptance criteria

1. Garbled report: **pass**. The new bullet at `commands/manage.md:2242-2245` sends a report with no verdict word that matches none of the three stops to the Rules missing-output handling: one rerun with the same inputs, an `issue:` logged, Needs you if the rerun is also malformed. That matches Rules (`commands/manage.md:2303-2305`). The base bullet ended babysitting quietly on any report without a verdict word. The prose-only Bug record in `ENG-243-implementer-4.md` (Bug evidence) quotes the base prose with its file and base SHA 17e2380, and it quotes the changed prose. The quoted base prose does show the defect.
2. Real stop: **pass**. At `commands/manage.md:2237-2241`, a report with no verdict word that states one of the three cases still ends babysitting quietly: no GREEN, no wait restart, no further babysitter, no handoff item, no `issue:`. The cases are PR not `OPEN`, no longer a draft, and head SHA changed, and the bullet says "match the case, not the exact wording", so the `<state>` and `<sha>` placeholders in `agents/babysitter.md:24-26` still match. "PR is no longer a draft, not babysitting" matches the second case.
3. Babysitter `description`: **pass**. `agents/babysitter.md:3` adds a stop report with no verdict word, sent when step 1 finds the PR not open, no longer a draft, or moved to another head, after GREEN, PENDING, RERAN, FIXED, and ESCALATE. This matches Tick step 1 (`agents/babysitter.md:19-26`, unchanged). Report back (`agents/babysitter.md:67`) agrees.
4. Load budget and allow coverage: **pass**. I ran `commands.lint` in the review scratch and it exited 0: `test_allow_coverage.py` 19 OK, `test_load_budget.py` 4 OK, plus the bash -n, py_compile, shellcheck, and migration-check steps.
5. No INVARIANTS.md regressions: **pass** (see Invariants).

## Invariants touched

- Rules agree across agents: **holds**. I grepped `agents/`, `commands/`, `pipelines/`, `references/`, and `docs/` for step-1 stop, no verdict word, the stop texts, and the babysitter's verdict list.
  - The only other statement is the `ci` retire list at `commands/manage.md:360` ("a step-1 stop report"), which stays true.
  - What the babysitter returns (description, Tick step 1, Report back) matches what Mode `babysit` expects.
  - The new malformed route agrees with the Rules missing-output rule.
- Merging stays gated: **holds**. No merge, ready, or create path was added; the quiet route still says "do not merge, un-draft".
- Plugin paths stay portable: **holds**. No path was added.
- State upgrades are never skipped, No owner answer is lost: not touched.

## Spec checklist

- Key surfaces: no field, schema, or verdict-block name changed.
- Scope: nothing out of scope was touched. The stop texts are unchanged, no verdict word was added, no script was changed, and `MANAGE_LIMIT` is unchanged. No open question exists.
- Engine invariants items: covered above.

## Test record

- `mutation-items.sh check <task checkout> origin/main ENG-243-implementer-4.md` exited 0 with no output. No test items: the diff adds or changes no test, which is right for a prose-only fix since CLAUDE.md forbids wording tests.
- No pre-existing test was edited.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so the review bot was skipped.

## Non-blocking notes

- `commands/manage.md:2238` and `agents/babysitter.md:67` were not rewrapped and run well past the roughly 100-column wrap of the lines around them. `manage.md` already has 443 lines over 100 columns, so this is not a convention finding.
- The ticket prescribes the rerun "with the same inputs", which has a limit. Suppose the babysitter pushed a FIXED commit and its report was then truncated. The rerun gets the old expected head, sees "head SHA changed", and ends quietly without recording the new SHA. That outcome is no worse than the base (which ended quietly at once), and an `issue:` is now logged. Recording a FIXED push that was lost to a garbled report would be a follow-up, outside this ticket.
- The `ci` retire list at `commands/manage.md:360` does not name a babysitter report that is malformed twice (Needs you). It also omits exit 5, and its general rule ("after the routing ends for that PR this pass") covers both. The ticket says this list stays true.

## Coverage

- Reviewed: `commands/manage.md` Mode `babysit` (lines 2180-2260), the drive-pass `ci` routing and `done` timing (lines 318-370), and Rules (lines 2295-2320). Also `agents/babysitter.md` in full.
- Read for conventions: `references/common.md`, `CLAUDE.md`, and `commands/upgrade.md` (style sources), plus REPO.md Review checklist "Every diff" and "Engine prompts".
  - The Engine prompts step trace is unchanged: the manager runs both routes. The rerun reuses the existing launch inputs (`FACTORY_DIR`, `PROJECT_DIR`, PR, expected head, tally), and no new file or status is read.
- UI inspection: not run. `commands.preview` is empty and the diff has no browser UI.
- No acceptance, browser, or end-to-end tests were run (by design).

## Verdict

verdict: APPROVE
tip: 1a4775e6821fbd7ee2fcd04c50423bc105607447
