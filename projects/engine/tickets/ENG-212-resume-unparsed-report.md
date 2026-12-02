# ENG-212: Resume an agent whose report has no verdict block instead of rerunning it

- **Type**: Chore
- **Component**: commands
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents (`agents/**`, `commands/manage.md`, `references/common.md` edited: the unparsed-report rule must read the same everywhere it is stated); Plugin paths stay portable (no absolute path added); Merging stays gated (`agents/**`, `commands/manage.md` edited, no PR step touched)
- **Unverified assumptions**: SendMessage to a finished subagent resumes it with its context and lets it write files again (the manager's existing ticket re-spec and format-fix paths rely on the same behavior; no test can run it)
- **LOC estimate**: 30 (prose only: one sentence in each of eight agents' Report back, the manage.md Rules bullet, one statement in common.md Reports)
- **Depends on**: ENG-211, ENG-210
- **On merge**: none
- **Source**: GitHub issue #292

## Context

When a verdict agent hands back a report with no `## Verdict` block, `scripts/verdict.py` exits 3 and `commands/manage.md` Rules treats it as a missing report: a full rerun of the agent (seven unparsed reports in one run caused three full review reruns). The work in such a report is usually complete and only the closing block is missing, so continuing the same agent to fix the report costs far less and keeps its context. This changes how the manager recovers from a format failure, not what any agent decides or what the owner sees; the rerun path stays for every case that cannot resume.

## Scope

- `commands/manage.md` Rules, the bullet on the eight verdict agents (the "exit 3 (unparsed, common.md Reports) is handled like a missing report" sentence): when `verdict.py` exits 3 with the reason `no ## Verdict heading` (the report exists but its block is missing), and this session launched that agent, continue it with SendMessage, giving the stderr line and saying to fix only the report, instead of rerunning it. Keep rerun-once (log an `issue:`, then Needs you if the rerun is also unparsed or missing) for: any other exit 3 reason, an agent this session did not launch (each new drive-loop pass; the same condition the ticket re-spec path already uses to choose SendMessage over a relaunch), and a resumed agent whose report is still unparsed. A resume is not a rerun: it does not use up the rerun, and it is logged as an `issue:` like a rerun. Exit 2 and a failed call stay under Needs you.
- The eight agents `agents/spec-gate.md`, `agents/ticket.md`, `agents/implementer.md`, `agents/docs.md`, `agents/review.md`, `agents/acceptance-test.md`, `agents/suite.md`, `agents/tech-lead.md`: in each Report back section, add one short statement for the resumed case: when continued with an unparsed-report message, rewrite only the report's closing block (add or repair the `## Verdict` block), redo no work, change no code, ticket, branch, or tip, then run the self-check again. The statement's shape is the same in all eight.
- `references/common.md` Reports, the Verdict block bullet that says the manager treats an unparsed report "like a missing report (rerun once, manage.md Rules)": it becomes untrue for the no-heading case; make it state both recoveries consistently with manage.md.
- Searched for other statements of the rule: `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, and `tests/` hold no other one. Not changed: `scripts/run-pass.py` (its docstring and rerun of an unparsed report), because the script driver runs one-shot sessions with no agent to continue; `commands/manage.md` "pass driver" `error` handling (the driver already made its rerun) follows from it. `scripts/verdict.py` is unchanged: the reason string `no ## Verdict heading` is its existing output. Tests asserting the unchanged driver behavior (`test_rerun_missing_and_unparsed` in `tests/acceptance/test_run_pass.py`, the `verdict.py` cases in `tests/acceptance/test_verdict.py`) keep their assertions.
- Do not edit `agents/implementer.md` or `agents/review.md` beyond the one Report back statement above; a later ticket edits other parts of both.

**Out of scope:** changing `verdict.py`'s grammar or exit codes; making `run-pass.py` resume a session; resuming for reasons other than a missing `## Verdict` heading; agents that write no verdict block.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `commands/manage.md` Rules says that exit 3 with the reason `no ## Verdict heading` from an agent this session launched is continued with SendMessage (stderr line given, report-only fix), not rerun (review-checked prose).
- [ ] The same Rules bullet keeps the rerun-once path for every other exit 3 reason, for an agent this session did not launch, and for a resumed agent whose report is still unparsed, and keeps exit 2 and a failed call under Needs you (review-checked prose).
- [ ] Each of the eight agents' Report back sections tells a resumed agent to change only the report's closing block and nothing else, then rerun the self-check (review-checked prose; same shape in all eight).
- [ ] `references/common.md` Reports no longer says an unparsed report is always rerun, and agrees with `commands/manage.md` Rules on both recoveries (review-checked prose).
- [ ] No script, test assertion, or `verdict.py` behavior changes; pre-existing tests keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-12-01 (review, text)

Source: reports/ENG-212-review-4.md; passed tips: none; bounced tip: 7d28fcf2f6026e866b0253db14ac54cf76e30a49

### Required fixes

- [ ] references/common.md:297 - (text) Replace "manager continues the agent to fix only the report when the block is missing (`no ## Verdict heading`) and this session launched it, and otherwise treats it like a missing report (rerun once; manage.md Rules). Other agents write no block, and only the missing-output rule applies to them." with "manager continues the agent to fix only the report when the block is missing (`no ## Verdict heading`) and this session launched it, and otherwise, or when the continued agent's report is still unparsed, treats it like a missing report (rerun once; manage.md Rules). Other agents write no block, and only the missing-output rule applies to them." (reflowed to the bullet's two-space indentation)
