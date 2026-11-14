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

### Delivery sequence

1. Acceptance harness for scripts first, so the checkout change is tested by it.
2. Task checkouts as clones, across every agent and script that creates, reuses, or removes one.

### Safety and contracts

- Existing state dirs with task worktrees must keep working or be migrated (migration + `stateVersion`).
- Every agent's statement of how task checkouts work must change together (invariant: rules agree
  across agents).
