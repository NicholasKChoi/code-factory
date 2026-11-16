# ENG-060 spec gate 2

**Verdict**: READY

Read at origin/main (after `git fetch origin`): commands/manage.md Batch gate steps 1, 2, 4 and Recorded PR head; scripts/checkout.sh `fetch_origin`, `set_clone_config`, `cmd_fetch`. The main checkout's working-tree manage.md is stale (line numbers differ from origin/main); I used origin/main.

## Spec-gate 1 gaps, re-checked

1. Baseline: now the synced origin head recorded in step 1 (checkout `origin/<branch>` after the sync), kept for the run only, with no `checkpoint.json` field. This closes the stale-`headSha` hole. Closed.
2. Criteria and scenarios: criteria 1 to 4 are restated against the new baseline. The unrecorded-owner-push scenario is added and gives "no move". Closed.
3. Unverified assumptions: `ls-remote` behaviors, the empty-output case, and the `fetch_origin` fallback are listed. Closed.

## Checks

- Grounding: the quoted text ("expected guard stop", the step 2 "(exit 4)" sentence, and the step 1 guard-stop text) exists at origin/main. `cmd_fetch` runs `fetch_origin` in the upper checkout, so simplify does move that checkout's `origin/<upper>`, as the ticket claims. `set_clone_config` sets `remote.origin.url` from the code repo's origin. `fetch_origin` falls back to last-fetched refs on failure, as the assumption says; that direction is fail-safe.
- Other docs: a grep of commands, agents, pipelines, references, README, docs, and CHANGELOG finds only the step 2 and step 4 statements. No statement in agents/tech-lead.md or elsewhere needs a change. Scope covers them.
- Tests: no test under tests/ references manage.md prose, and checkout.sh stays unchanged, so no existing test depends on the change.
- Criteria: the scenario criteria are observable in the prose and diff. The search criterion is about doc wording only, which is allowed. No stale-number, quoted-code-name, or guessed-literal criteria.
- Invariants: "Rules agree across agents" and "Merging stays gated" are named; the criteria do not contradict them. Contracts: no new schema, config, or function. The ticket adds no state field, so no migration is needed.
- Open questions: none. Q56 is cited as answered (reports/run-20261116-1058.md), and the body follows it.
- Dependencies and size: none, about 30 lines of prose. Milestone `none` needs no design decision.
- Diagram: present and matches Scope.
- On merge `none`: correct. Risk `high` is acceptable (control loop on the merge path; understating is the worse error).
- Input validation: n/a. No throwaway overlap: no other open ticket touches step 4's re-check.

## Notes (non-blocking)

- Step 1 Scope says "each update task's sync call", but update versus new versus skipped is decided after the sync. Scope already says that decision is unchanged. The implementer should record the synced origin head for every synced task whose sync passed. Only update tasks use it in step 4.
- "Own-commit check passes" is skipped when the post-sync tip equals the PR's recorded head (step 1 additions). Treat a skipped check as not failed, so the head is still recorded. The implementer will likely read it that way.
- A manager session that resumes or compacts mid-gate loses the in-memory record. Step 4 then runs `checkout.sh task`, which is the fail-safe path. The ticket already says this for "no record".
