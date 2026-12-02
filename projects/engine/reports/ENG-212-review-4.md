# ENG-212 review 4

- Branch `eng-212-resume-unparsed-report`, tip 7d28fcf2f6026e866b0253db14ac54cf76e30a49, base `origin/main` (ENG-210 and ENG-211 are integrated, so the branch is not stacked). Full review (first review of this ticket).
- Type Chore, prose only: 8 agent Report back statements, the `commands/manage.md` Rules bullet, and one bullet in `references/common.md` Reports.

## Blocking findings

1. `references/common.md:297-299` - contract (text) - The new sentence says the manager "continues the agent to fix only the report when the block is missing (`no ## Verdict heading`) and this session launched it, and otherwise treats it like a missing report". A resumed agent whose report still has no heading meets the "continue" condition again (this session launched it, the heading is still missing), so read literally this sentence resumes it again with no limit. `commands/manage.md:2286-2288` says that case is rerun ("a resumed agent whose report is still unparsed ... rerun once as above"). Acceptance criterion 4 requires common.md to agree with manage.md Rules on both recoveries, and the Rules-agree invariant requires the same rule everywhere. Direction: replace lines 297-300 (from "manager continues" to "Other / agents write no block, ...") with this text, keeping the bullet's two-space indentation:
   "manager continues the agent to fix only the report when the block is missing (`no ## Verdict heading`) and this session launched it, and otherwise, or when the continued agent's report is still unparsed, treats it like a missing report (rerun once; manage.md Rules). Other agents write no block, and only the missing-output rule applies to them."
   The replacement keeps these facts: it covers the eight agents (the sentence's existing subject); the manager continues the agent to fix only the report; the trigger is the missing block with reason `no ## Verdict heading`; the condition is that this session launched the agent; every other case is treated like a missing report, rerun once, with a pointer to manage.md Rules; other agents write no block and only the missing-output rule applies to them. It adds only the still-unparsed case. It also rejoins the stray line break after "Other".

## Acceptance criteria

1. pass - `commands/manage.md:2282-2285`: exit 3 with reason `no ## Verdict heading`, from an agent this session launched, is continued with SendMessage; the manager gives the stderr line and says to fix only the report. The reason string matches `scripts/verdict.py:264`, and the stderr form is `verdict.py: unparsed: <reason>` (verdict.py:71, 462).
2. pass - `commands/manage.md:2286-2288`: any other exit 3 reason, an agent this session did not launch (each new drive-loop pass), and a resumed agent whose report is still unparsed all rerun once "as above"; exit 2 and a failed call stay under Needs you. The resume logs an `issue:` and does not use up the rerun.
3. pass - the same three-line statement follows the self-check line in each Report back section: agents/spec-gate.md:151, ticket.md:314, implementer.md:179, docs.md:75, review.md:255, acceptance-test.md:126, suite.md:77, tech-lead.md:267. It is identical in all eight. implementer.md and review.md have no other edits.
4. fail - common.md no longer says an unparsed report is always rerun, but it contradicts manage.md on the resumed-and-still-unparsed case (blocking finding 1).
5. pass - `git diff --stat origin/main...HEAD` touches only `agents/*.md`, `commands/manage.md`, and `references/common.md`. No script, test, or `verdict.py` change. `mutation-items.sh` prints no items.
6. pass - see Invariants.

Chore check: an owner sees no change in behavior (the change is only how the manager recovers from a format failure), and no test assertion changes.

## Invariants touched

- Rules agree across agents: holds for the manage.md bullet and the eight agent statements. It does not hold for common.md (finding 1). I grepped `agents/ commands/ pipelines/ references/ docs/ README.md` for `unparsed`, `missing report`, `rerun once`, and `SendMessage`. No other statement of the rule exists. `scripts/run-pass.py:59` still reruns an unparsed report, which the ticket keeps out of scope because the script driver has no agent to continue.
- Plugin paths stay portable: holds. The diff adds no path.
- Merging stays gated: holds. The diff adds no PR step.
- State upgrades are never skipped: not touched (no template, migration, or state format change).

## spec-checklist

- Key surfaces: the `## Verdict` block format is unchanged, and `verdict.py` is unchanged.
- Out of scope (CONTEXT.md, PROJECT.md, ticket): nothing out of scope is implemented. `run-pass.py` and the `verdict.py` grammar are untouched.
- Open questions: none were answered with an invented constant.
- Engine invariants: see above.

## Tests and mutation record

The diff adds or changes no test. `mutation-items.sh <checkout> origin/main` prints `at 7d28fcf2 e3b0c44298fc1c14`, the empty hash, and lists no items. The implementer report quotes no hash and lists no rows, which is consistent: there are no items to record and no test file differs from the base.

## Lint

`commands.lint` exits 0. No script changed. Shellcheck either ran clean or reported itself skipped; the run printed nothing.

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so this section was skipped.

## Non-blocking notes

- The agent statement says "rewrite only the report's closing block", but `references/common.md:279-280` says "Never overwrite an existing report; when the path exists, take the n one above". spec-gate and suite have Write but not Edit, so for them fixing the block means overwriting their own report. If a resumed agent follows the common.md rule and writes a new `n` instead, the manager re-checks the old path, finds it still unparsed, and falls back to the rerun. That is safe but wastes the resume. Consider "rewrite only the closing block of that same report file" in the eight statements, or an exception in common.md for an agent fixing its own report.
- The manage.md parenthetical "(the same condition the ticket re-spec path uses ...)" slightly overstates the match: the re-spec path (manage.md:1005-1009) also requires the same model. The ticket's Scope prescribes this wording, and the effect is harmless.

## Coverage

- Reviewed the full diff (10 files). Read the manage.md Rules context (2270-2292), the ticket re-spec SendMessage condition (1000-1020), `scripts/verdict.py` (reason strings, stderr form), and `scripts/run-pass.py` rerun lines.
- REPO.md Review checklist: Every diff (no REPO.md field change; `${CLAUDE_PLUGIN_ROOT}` usage unchanged; I grepped rule consistency across the tree) and Engine prompts. The resume step is run by the manager via SendMessage, which exists only within a session. The bullet restricts resume to agents this session launched, so a headless drive pass that cannot resume falls back to the rerun. Sections for Scripts, Bot, Hook, and Shared code were not touched.
- There is no REVIEW.md at the repo root. No UI is involved (`commands.preview` is empty), so no inspection ran. No LSP was needed because the change is prose only.
- Assumption I could not verify: that SendMessage resumes a finished subagent. The ticket already records this under Unverified assumptions.

## Required fixes

- [ ] references/common.md:297 - (text) Replace "manager continues the agent to fix only the report when the block is missing (`no ## Verdict heading`) and this session launched it, and otherwise treats it like a missing report (rerun once; manage.md Rules). Other agents write no block, and only the missing-output rule applies to them." with "manager continues the agent to fix only the report when the block is missing (`no ## Verdict heading`) and this session launched it, and otherwise, or when the continued agent's report is still unparsed, treats it like a missing report (rerun once; manage.md Rules). Other agents write no block, and only the missing-output rule applies to them." (reflowed to the bullet's two-space indentation)

## Verdict
verdict: REQUEST_CHANGES
tip: 7d28fcf2f6026e866b0253db14ac54cf76e30a49
text-only: yes
