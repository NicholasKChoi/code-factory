# code-factory engine: Milestones

<!-- One section per milestone. The planner turns a milestone into tickets; status reports coverage. -->

## M1: Sandbox-safe task checkouts and a scripts acceptance harness

**Outcome:** a sandboxed session can create, use, and remove task checkouts without writing to the code
repo's `.git/worktrees` (GitHub issue #28), and the plugin's shell scripts have an acceptance harness
that runs them against a scratch code repo and state clone, so the acceptance gate stops reporting
SKIPPED on script changes.

### Exit criteria

Each criterion gets an id so tickets and evidence can point at it. Mark the kind:
`code` (tickets can satisfy it), `ops` (a human action: rollout, agreement, sign-off), or `evidence`
(a measurement or report).

| id | criterion | kind | covered by | status |
|----|-----------|------|------------|--------|
| M1.1 | `commands.acceptance` runs an acceptance harness that builds a scratch code repo (with an origin) and a state clone under a temp dir and runs plugin scripts against them; REPO.md `acceptanceHarness` and `commands.acceptance` name it | code | ENG-001 | done |
| M1.2 | The harness covers `init-state.sh`, `locate.sh`, `lock.sh`, `graph.sh`, `discovery.sh`, and every script step that creates, reuses, or removes a task checkout | code | ENG-001, ENG-002, ENG-003, ENG-004, ENG-005 | done |
| M1.3 | Task checkouts (implementer and acceptance-test) are standalone clones under `worktreeRoot`; creating, reusing, and removing one never writes to the code repo's `.git/worktrees` | code | ENG-003, ENG-006 | done |
| M1.4 | Scratch checkouts (review, suite, rebase, babysit, ticket, debug) follow the same model, and every agent, pipeline, and manage.md statement of it agrees | code | ENG-004, ENG-006 | done |
| M1.5 | A state dir with existing task worktrees upgrades through a migration and `stateVersion` bump, without losing an in-flight task branch | code | ENG-005 | done |
| M1.6 | One sandboxed drive pass takes a ticket from `ready` to an opened PR using clone checkouts, with no worktree `issue:` line in its run log | evidence | | open |

### Delivery sequence

1. Acceptance harness for scripts first, so the checkout change is tested by it.
2. Task checkouts as clones, across every agent and script that creates, reuses, or removes one.

### Safety and contracts

- Existing state dirs with task worktrees must keep working or be migrated (migration + `stateVersion`).
- Every agent's statement of how task checkouts work must change together (invariant: rules agree
  across agents).
