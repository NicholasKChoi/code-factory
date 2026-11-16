# ENG-045 spec gate 2

**Verdict: READY**

Checked against origin/main (fetched).

- Grounded scope: manage.md Batch gate step 1 (own-commit list, check, patch-id note, human-stop) and step 4 re-check exist as described. implementer.md and docs.md "Checkout and branch" exist with the non-zero-exit `blocked` stop. acceptance-test.md and debugger.md call `checkout.sh task` as the ticket says. common.md has a Checkouts section.
- Replay premise holds: `cmd_task` sets `prev` from `refs/remotes/origin/<branch>`, and `guard_replay` exits 4 on an empty `prev`. The no-origin skip is therefore correct.
- Tests and docs: no test, doc, README or pipeline mentions own-commit, patch-id or "Checkout and branch" text. Criteria 6 and 7 hold. The only other readers are tech-lead.md line 109, which describes the manager and stays accurate.
- Criteria are observable (grep over prompt wording, diff checks). They name no stale counts or lists. The criterion 3 search is over prompt text, not code.
- Invariant "Rules agree across agents" is named and addressed. Risk `standard` is right: the touched files are not in `criticalPaths` and no strong-model trigger applies. On merge is `none`. Open questions: none. Unverified assumptions: none, which fits since git behavior is exercised by existing checkout.sh tests.
- No overlap with open tickets: ENG-044 and ENG-046/047 touch checkout.sh tests or messages, which are out of scope here.

Notes (non-blocking):
- Criterion 6 is a negative search. Run it after the edit over `docs/guide.md`, `README.md`, `pipelines/`, `agents/`, `commands/` and `references/`. Include the "manager" phrasing at tech-lead.md line 109, which should be fine because it states the manager's own rule.
- ENG-045 is `needs_spec` in TASK-GRAPH. The manager must update it to `spec_ready`.
