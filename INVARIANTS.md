# Invariants

Rules no change may break, whichever project makes it. Spec-review blocks on a violation; tech-lead
escalates one to a human. Write each as a checkable statement, the paths it guards (`Paths:`, globs;
omit only for a rule that holds everywhere), and the most likely way it gets broken.

<!--
Example:

## Refunds never exceed the charge
The total refunded on an order is at most the amount captured.
Paths: src/billing/**, src/orders/refund*.ts
Likely break: a partial refund that checks only its own amount, not the running total.
-->

## Rules agree across agents
Every rule, status, verdict, and file format is stated the same way in every agent, command, pipeline,
and reference, and what an agent returns matches what the manager expects back.
Paths: agents/**, commands/**, pipelines/**, references/**
Likely break: a rule changed in one prompt while its other statements elsewhere stay stale.

## State upgrades are never skipped
Any change to a REPO.md field, a state file format, or the state dir layout ships with a migration in
migrations/ and a stateVersion bump in templates/REPO.md.
Paths: templates/**, migrations/**, scripts/*state*.sh, scripts/*state*.py, scripts/init-state.sh, scripts/init-state.py
Likely break: a new template field that existing repos never receive.

## No owner answer is lost
An answer the owner gives on Discord, by button or text, reaches QUESTIONS.md, even when acknowledged
late or sent during a bot restart.
Paths: bot/**
Likely break: Discord's 3-second interaction window, or a restart mid-sync.

## Merging stays gated
No path opens, un-drafts, or merges a PR outside the tech-lead gate and manage.md Auto-merge.
Paths: agents/**, commands/manage.md, pipelines/**, scripts/**
Likely break: a new agent or script step that calls gh pr create, ready, or merge.

## Plugin paths stay portable
Commands and agents refer to plugin files only as ${CLAUDE_PLUGIN_ROOT}/..., never by absolute path.
Paths: commands/**, agents/**, pipelines/**
Likely break: a path pasted from a local session.

