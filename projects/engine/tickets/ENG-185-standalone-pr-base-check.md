# ENG-185: Refuse to open a standalone PR on another task's branch

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 30 (scripts/pr.sh `create` check and header ~25; agents/tech-lead.md step 4 and commands/manage.md Batch gate prose ~5)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "(standalone bug) A standalone PR was opened stacked on another standalone PR" (owner via session, 2026-11-28)

## Context

A standalone PR (every row `milestone=none`) was opened with another task's branch as its base, although the Graph rule says a standalone task never stacks. The base is only prose: `commands/manage.md` Batch gate hands tech-lead a task-to-branch-to-base list, tech-lead passes the `<base>` argument through to `scripts/pr.sh` `create`, and `create` passes it to `gh pr create --base` without looking at the graph, so a wrong base in the list opens a stacked PR and no test or gate sees it. Which step of the list put the wrong base there is not established from the code (the rows had no `dependsOn`, and Batch gate only stacks a new task on a dependency); the script check below stops the symptom whatever its source, and the first scope item is the check, not a fix to the list-building prose.

Docs: `docs/guide.md` (the `PR` row naming `pr.sh` and tech-lead opening the PRs), `commands/manage.md` Graph rules and Batch gate, `agents/tech-lead.md` step 4

## Scope

- `scripts/pr.sh` `create`: before any `gh` call, read the graph rows of the given ids (and the `branch` cell of every row, parsed from `TASK-GRAPH.md` the way the `pr_title` python block does; `pr.sh` does not call `graph.sh`). When any given id has `milestone=none` and `<base>` equals the `branch` cell of any graph row, print a stderr message that names the refused base and says a standalone PR bases on the base branch (wording is the implementer's), and exit 2 with no `gh` call. A `milestone=none` id whose base is not a row's branch (the base branch) and a milestone id with any base are unchanged. Update the header (the `create` paragraph and the exit-2 list). `pr.sh` already parses `TASK-GRAPH.md` itself for `title` (`pr_title`), so no new script is needed.
- `agents/tech-lead.md` step 4: say a standalone task's base is `baseBranch`, never another task's branch, and that exit 2 from `create` for this reason is reported as `NEEDS_HUMAN_REVIEW` with the script's message like any failed `create`. `commands/manage.md` Batch gate step 1 (the task-to-branch-to-base list): state that a standalone task's base entry is `baseBranch`; the script check is the backstop.
- Existing tests: `tests/acceptance/test_pr.py` `CreateTest` and the `PrCase.graph` rows it builds give every row one shared branch value; any test that calls `create` with a standalone id and a base equal to a row's branch cell must pin a distinct base. The implementer lists every test it edits.
- Other sites of the rule "a standalone task never stacks" (`commands/manage.md` Graph rules, `pipelines/standalone.md`, `docs/guide.md` `PR` row) already state it and stay as they are, except that `docs/guide.md` `PR` row gains that `pr.sh` refuses a stacked standalone PR.

**Out of scope:** finding and rewriting the list-building prose beyond the sentence above; a base check for milestone tasks; `pr.sh body`, `footer`, or retargeting an already-open stacked PR; checking against archived rows; reading `REPO.md` from `pr.sh`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] A regression test in `tests/acceptance/test_pr.py` (fails at the base, where `create` calls `gh`): `create` for a `milestone=none` id whose base equals another row's `branch` cell exits 2, prints a stderr message containing the refused base name, and the fake `gh` records no call.
- [ ] A test covers the passing side: `create` for a `milestone=none` id with the base branch as base still opens the PR (one `gh pr create` with that base), and a milestone id with another row's branch as base still opens it; a mutation that refuses every base, or every milestone row, fails a test.
- [ ] A test covers a batch of several ids where only one is `milestone=none`: the stacked base is refused.
- [ ] Pre-existing `create` tests keep their assertions or are edited only to pin a distinct base, as Scope says.
- [ ] `agents/tech-lead.md` step 4 and `commands/manage.md` Batch gate state that a standalone task's base is `baseBranch` and how a refusal is reported; `docs/guide.md` `PR` row states the refusal. (review-checked against the script header)
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-28

- Scope and criterion 1 dictated an exact stderr sentence, and the note said `graph.sh list` was used.
- Now the message must name the refused base and say a standalone PR bases on the base branch; criterion 1 asserts only the base name; the note says `pr.sh` parses `TASK-GRAPH.md` itself.
- No branch work exists.
