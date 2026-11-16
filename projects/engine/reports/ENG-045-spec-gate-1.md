# ENG-045 spec gate 1

Verdict: NEEDS_SPEC

Read at origin/main (4e8a59d). Checked: agents/implementer.md, docs.md, acceptance-test.md, debugger.md, commands/manage.md (Batch gate step 1, step 4), scripts/checkout.sh header and guard_replay, REPO.md criticalPaths, INVARIANTS.md.

## Gaps

1. Scope, the rule for agents - the pre-call list has no answer when `origin/<branch>` does not exist yet - An implementer rework pass can run before tech-lead has pushed the branch (task branches stay off origin until then). `git log origin/<branch>..<branch>` then fails, and the ticket says a failed list command stops the agent as `blocked`. That blocks every such rework pass. The manager never meets this because it only syncs tasks with an open PR. checkout.sh cannot replay either: guard_replay exits 4 when there is no previous origin tip. Proposed fix: add a skip condition and a criterion. The check is skipped when the checkout did not exist, the checkout held no `origin/<branch>` before the call, or the tip is unchanged. A failed list command is `blocked` only when `origin/<branch>` existed. Add a criterion for it (criteria 1-2 currently list only the first and last skips).

2. Scope, third bullet - moving the definitions to common.md is not specified for the manager-only parts - manage.md's current definition mixes the generic check with manager-only parts: "or the PR's recorded head" in the skip rule, the dependents leaving the batch, and the human-stop wording. The ticket says "no second copy" and also "manager's behavior stays", so the implementer must guess the split. Proposed fix: say that common.md holds the list command, the pre-call record, the compare rule and the generic skip. manage.md keeps only its additions (PR recorded head skip, dependents leave the batch, Needs you).

3. Acceptance criterion 3 - "no longer carries a differing definition" is unverifiable - Proposed rewrite: the list command (the `git log -p --reverse origin/<branch>..<branch> | git patch-id --stable` pipeline) appears in exactly one file, `references/common.md`, and manage.md Batch gate steps 1 and 4 refer to that definition. This is a doc and wording search, so it is allowed.

4. Acceptance criterion 1 - "every agent prompt that runs `checkout.sh task` on a checkout that may already exist" is open-ended - The Scope already settles the set: implementer.md and docs.md. Acceptance-test and debugger are conditional on "reading shows an existing-checkout call". Proposed fix: name implementer and docs in the criterion. Say that acceptance-test (missing-checkout call only) and debugger (new `debug/<id>` branch) stay unchanged, or that any other agent that calls `checkout.sh task` on an existing checkout gets the rule. At the base debugger.md:47 uses `debug/<id>`, so it is a first-time create.

## Checks that passed

- Grounded scope: the files exist and the quoted wording ("on the first pass and on rework alike") matches implementer.md and docs.md. The manage.md terms "Own-commit list", "Own-commit check" and "pre-call record" exist at lines 772-794.
- Docs: grep of origin/main docs, README.md, pipelines, agents, references and commands found no statement that only the manager checks. Only agents/tech-lead.md:108-112 and manage.md describe the manager's check. They stay accurate, but the implementer should confirm tech-lead.md line 109 still reads correctly (invariant "Rules agree across agents").
- Tests: checkout.sh and its acceptance tests are untouched, so no test depends on the change.
- Risk `standard` is right: prompt text only, and no criticalPaths entry applies.
- Open questions: none. Unverified assumptions: none is correct, since git patch-id and checkout.sh are local and real.
- On merge: `none` is correct. No ids or numbers are pinned.

## Notes

- Status `blocked` exists in implementer and docs. Say it is reported with the same message form as the exit-4 stop.
- The manager's note that a patch-id hashes context lines (a base change next to the hunks gives a false human-stop) should move to common.md with the definition, since agents now hit it too.
