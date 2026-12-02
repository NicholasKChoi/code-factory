# ENG-212 spec-gate (round 2)

Ticket: `projects/engine/tickets/ENG-212-resume-unparsed-report.md`. Read at `origin/main`.

ticket-lint with `--graph` and `--spec`: no errors or warnings. The graph row matches the ticket (Depends on ENG-211, ENG-210, standard, no milestone).

## Checks

1. Grounded scope: pass. All eight agent files exist, each with a `## Report back` section. `commands/manage.md` Rules has the quoted "exit 3 (unparsed, common.md Reports) is handled like a missing report" sentence (line 2279). `references/common.md` has the "like a missing report (rerun once, manage.md Rules)" sentence (lines 294-295). `scripts/verdict.py` raises `Unparsed("no ## Verdict heading")` (line 264), so the quoted reason string is exact.
2. Testable criteria: pass. Every criterion is on prose in prompt or doc files that no test can run, so review confirmation is allowed. The no-change criterion is checkable by diff. Searches of `tests/`, `docs/`, `pipelines/`, `README.md` and `scripts/run-pass.py` found no test asserting this wording. The `run-pass.py` docstring (line 59) is excluded in Scope with a reason.
3. Open questions: none.
4. Invariants: the three named fit the touched paths.
5. Contracts: no new names. The "this session launched" condition matches the existing ticket re-spec SendMessage path (manage.md ~1004).
6. Size: about 30 lines of prose, which is fine.
7. Diagrams: not required.
8. Decisions: no conflict found.
9. On merge: `none`, which is correct.
10. Risk: standard. No `strongModelTriggers` or `criticalPaths` symbol changes.
11. Docs: the only statements of the rule are manage.md:2279 and common.md:294-295. Both are in Scope. `docs/guide.md` only mentions `verdict.py` as a gate check and does not state the rerun rule. `manage.md` line 328 (pass driver `error`) is correctly left unchanged.
12. Input validation: not applicable.
13. Correct as written: pass. Quoted code and wording match the base. A Chore is right because only manager and agent recovery prose changes, with no rendered output, message or assertion.
14. No throwaway work: ENG-213 and ENG-214 depend on this ticket. ENG-213 edits the mutation-record text in implementer.md and review.md, which the Scope note already separates.
15. Unverified assumptions: SendMessage resume is listed.
16. Not applicable (standard risk).
17. Rule exceptions: the resume path is an exception to "unparsed means rerun". Both statements of the rule (manage.md and common.md) are edited, and the eight agent statements are consistent. The search of `agents/`, `commands/`, `pipelines/`, `references/` and `docs/` found no other statement.

## Notes

- Tech-lead can have created a PR before its report fails to parse. Resuming only rewrites the closing block, which is safe. Rerunning tech-lead is the riskier path, so the resume rule is an improvement.

## Verdict
verdict: READY
