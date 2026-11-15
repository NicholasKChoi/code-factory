# ENG-006 implementer report 1

- Ticket: ENG-006 (rewrite every checkout statement for clone-based checkouts)
- Branch: eng-006-rewrite-checkout-statements
- Tip SHA: 73ac991
- Checkout path: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-006-rewrite-checkout-statements
  (made with `checkout.sh task ... main`; base f3db81b)

## Files touched

- references/common.md: `Worktree safety` becomes `Checkouts` (checkout.sh only, never `git worktree add`, no hand deletes incl. exit-2 refusals and `.tmp-*`, exit 4/5 -> blocked, failed remove = deferred cleanup, stash rule restated for clones); Shell-commands and Reports "worktree" wording.
- commands/manage.md: `### Worktrees` becomes `### Checkouts` with the names table, leftover-scratch `remove` and its exit handling, `clean` at run/drive/babysit start with every `kept` reason logged under `cleanup:`, debug-branch removal, legacy handoff naming both `/code-factory:upgrade` and a `convert` rerun; issue example, deferred-cleanup sentence, LSP line, implementer step, Simplify rebase-up order, SHA check command.
- commands/init.md: "task worktree" -> "task checkout (clone)".
- agents/implementer.md, agents/docs.md: checkout section with `checkout.sh task "$PROJECT_DIR" <branch> <base>` on every pass; "checkout path" in description and report; implementer Bug check in scratch `regress-<id>`.
- agents/acceptance-test.md: task checkout; recreate with `task` and no base; `fetch` of the dependency branch when stacked; diff against dependency branch or `origin/<baseBranch>`; exit 3 is BLOCKER.
- agents/review.md: scratch `review-<branch>` with branch (+ dependency); UI inspection serves the task checkout.
- agents/suite.md: scratch `suite-<batch>` at the tip SHA with the top branch listed; remove via checkout.sh.
- agents/tech-lead.md: scratch `tech-lead-<batch>`, local branch diffs, `git push origin <branch>` bottom up, no force, rejected push stops the batch; scratch removed after the report.
- agents/rebase.md, agents/babysitter.md: scratch from `origin/...`, removed after the report.
- agents/ticket.md, agents/spec-gate.md: dependency reads via `git -C <task checkout> show`, `origin/<branch>`, or scratch `ticket-<id>`/`spec-<id>`; main-checkout rule kept; ticket mutation check in scratch `ticket-<id>`.
- agents/debugger.md, pipelines/debug.md: scratch `debug-<id>`; `debug/<id>` as a task checkout pushed from there; confirm step deletes the remote branch, then `checkout.sh remove ... debug/<id>`.
- agents/discovery.md: lint drift in scratch `discovery-lint`.
- agents/research.md: "never a checkout or the main checkout".
- docs/guide.md: task and scratch checkouts (clones) under `worktreeRoot`, the model in short.
- CHANGELOG.md: one Unreleased entry.

## Tests

No code changed; no unit tests written (docs-only ticket). `commands.unit`: 71 run, OK (18 skipped, discord.py absent). No test under `bot/tests` or `tests/` reads prompt text (grep for `agents/`, `references/common`, `commands/manage` in both found nothing). No pre-existing test edited. No mutation checks (no tests written).

## Codegen, build, lint

- codegen: not set. build: not set.
- lint (`commands.lint` via run.sh): pass.

## Acceptance self-checks

- `git grep -nE "git worktree (add|remove|prune)" -- agents commands pipelines references docs`: two matches, both prohibitions (common.md "Never `git worktree add`"; manage.md "No step ... runs `git worktree prune`").
- `git grep -niE worktree` remaining matches: `worktreeRoot` paths, state-dir text (init.md, manage.md Commits, guide.md), `isolation: worktree`, legacy handoff (exit 5 / `legacy worktree` / `normal-shell:`, and guide.md "Task worktrees from older versions are converted by `/code-factory:upgrade`"), init/upgrade "main checkout or any worktree".
- No `Worktree safety` references remain.
- `git diff --name-only f3db81b...HEAD`: 19 files, all under agents/, commands/, pipelines/, references/, docs/, plus CHANGELOG.md.
- No absolute plugin path in any changed prompt line.

## checkout.sh header vs design

No conflict affected a statement. The header lists more exit-2 cases for `remove` (a non-directory, a path inside another checkout) and exit 1 for `task` at a plain dir/untagged/scratch path; common.md's exit-2 examples are worded "such as", so they stay true.

## Deviations and judgment calls (for review)

- Agents without a blocked/BLOCKER verdict: tech-lead reports a failed `scratch` (and a rejected push) as `NEEDS HUMAN REVIEW - no PRs opened` with the message (the manager routes that to human-stop); rebase "stops and reports"; babysitter returns ESCALATE; debugger returns ESCALATE; ticket names the failure in its report; spec-gate puts it under Notes and judges from file reads (the scratch is optional for it); discovery skips the lint-drift check and says so. common.md says exit 4/5 is "`blocked`, or your role's BLOCKER-style verdict".
- common.md and manage.md say "Ticket branches ... stay off origin until tech-lead pushes them" and guide.md adds that the debugger pushes `debug/<id>` for previews, since the debugger's branch is pushed by the debugger.
- common.md stash rule reworded (clones do not share a stash): "A stash dies with its checkout when `checkout.sh remove` deletes it; commit instead."
- docs.md `<base>`: "the base the manager names, `origin/<baseBranch>` for a root task" (was hard-coded `origin/<baseBranch>`).
- manage.md issue example line now reads `15:06 issue: auto mode blocked checkout.sh scratch; review returned BLOCKER`.

## Doc claims

- common.md "A checkout is a standalone clone of the code repo under `$FACTORY_DIR/<worktreeRoot ...>/`": scripts/checkout.sh header lines 2-4.
- common.md/manage.md/guide.md "Ticket branches move between checkouts by local fetch": checkout.sh header (`fetch`, scratch listed branches, `task` bare base).
- common.md ".tmp-* ... an in-progress create that only `checkout.sh clean` removes": checkout.sh header (clean removes `.tmp-<slug>@*`); no other subcommand removes them.
- common.md "A stash dies with its checkout when `checkout.sh remove` deletes it": remove does `rm -rf` of the clone (header: "Deletes <root>/<name or branch>"), and the stash lives in the clone's own `.git`.
- common.md "anywhere inside a checkout, which is deleted after you return or once its task is retired": scratch removed after report; `clean` removes task checkouts only on retired rows (header).
- manage.md `clean` "removes this project's scratch checkouts and in-progress creates ..., and task checkouts whose rows are all retired": checkout.sh header, clean paragraph.
- manage.md "exit 1 is deferred cleanup; exit 2 is a refused target (a task checkout, an untagged clone, or a dir holding checkouts); exit 5 ...": header exit codes 1, 2, 5.
- tech-lead "a plain push still suffices, because `checkout.sh task` reconciles each task branch onto a rewritten `origin/<branch>`": header `task` (reset when `git cherry` finds no local-only commits); design "suite, tech-lead" row.
- pipelines/debug.md "`checkout.sh clean` keeps (`debug branch`)": header clean ("kept when the branch is under debug/").
- pipelines/debug.md "removes its task checkout and with it the local branch": the branch lives only in the clone, which remove deletes. (A pre-migration `refs/heads/debug/<id>` in the code repo would remain; converted legacy branches are kept by design.)
- acceptance-test "Without a base, a branch that exists nowhere is exit 3": header exit 3.
- review/suite/tech-lead "fetches each listed branch from its task checkout (or origin) into a local branch": header `scratch`.

## Invariant check

- Rules agree across agents: names table in manage.md matches each agent's own statement (name, ref, listed branches); every `checkout.sh` call uses `${CLAUDE_PLUGIN_ROOT}` and `"$PROJECT_DIR"`; cross-refs name `common.md Checkouts`.
- Plugin paths stay portable: upheld.
- Merging stays gated: tech-lead's push stays the only push of task branches; no step opens, un-drafts, or merges a PR; only rebase force-pushes.

## Unverified assumptions added

None beyond those the ticket lists.

## Out-of-scope findings

- agents/babysitter.md keeps `git add -A` in a clone (ticket Out of scope; BACKLOG item already intended).
- `discovery-lint` scratch name is not project-scoped: a second project's discovery would hit exit 2 on another project's leftover `discovery-lint` scratch until that project's `clean` runs (design names it this way).

## Status

needs_review
