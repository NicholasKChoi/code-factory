# ENG-006 spec-gate report 2

Base: origin/main (d0b15a2). ENG-003 to ENG-005 are not integrated, so `scripts/checkout.sh` does not exist yet. Behavior was checked against design/M1.md (the amended exit-5 and manage.md rows) and the base prompts.

## Verdict: READY

## Gaps

None.

## Checked

- Gap 1 from report 1 is closed. The grep criterion now allows prohibitions (common.md never-`git worktree add`, manage.md no-`prune` wording). Its allowed-match list covers `worktreeRoot`, the state dir, `isolation: worktree`, legacy handoffs, and the init/upgrade "any worktree" sentences. I re-grepped the base: every remaining `worktree` hit outside the ticket's rewrite list is one of those (manage.md:222, guide.md:130-132, init/upgrade).
- Re-spec 2 matches the amended design. The manage.md row names both `/code-factory:upgrade` and a `checkout.sh convert` rerun. Scope item 2 and the manage.md criterion carry both halves, and the design's exit-5 row (stderr names both) agrees.
- Grounded scope. The quoted lines exist at base: common.md 61/62/69-81/186-187, manage.md 103/184/190-191/222/417-441/606/698-700, the tech-lead `origin/<branch>` diff at line 20 and `push -u` at line 64, ticket.md 136-138, debug.md 31/47, guide.md 133-134, and the ticket/spec-gate "task branches stay local" wording. Other hits (debugger 25/26/30/45/46/82, discovery 69, research 23, babysitter 29/37-47, rebase 25-26, review 21-26/44-48, suite 14-31) are all covered by items 1-13.
- No other prompt statement of the model exists. A repo-wide grep (templates, scripts, hooks, README, CONTEXT.md, LESSONS.md, spec-checklist.md, BACKLOG.md) finds worktree text only in scripts, which are out of scope and about the state dir, and in `templates/REPO.md`, which ENG-005 owns. The state `REPO.md` comment is instance state, not shipped.
- Tests. Nothing in `bot/tests` or `tests/acceptance` reads prompt text. The cross-reference to `Worktree safety` appears only at manage.md:191, which Scope item 2 rewrites. The "Existing tests" rule is adequate.
- Criteria are testable, and none pins a count or list that goes stale. The grep criterion is doc wording, which is allowed. The "clean's six reasons" list comes from design constants.
- Invariants: all three named entries are right, and "Rules agree across agents" is the driver. Contracts match design/M1.md (subcommand forms, exit codes, `clean` reasons, names table). Risk `high` is right. On merge `none` is valid. Diagrams are present. Open questions are `none`. The schema-library check does not apply. No overlap with ENG-003 to ENG-005, which touch scripts, migrations, and the template only. Unverified assumptions cover the sandbox write/push, the scratch push with no upstream, and the migration's exit 3.

## Notes

- The criterion "No statement anywhere in `agents/` or `commands/` tells ... any other agent besides rebase to force-push" is about git pushes. `--force` also appears for lock acquisition (`commands/manage.md:54`, `commands/managers.md:17`). Review should read the criterion as git-push-only.
- common.md's exit-5 rule points at `/code-factory:upgrade` only, as the design row does. The script's stderr message (carried in the `blocked` text) names the `convert` rerun too, so the statements agree. The implementer could add "or the printed `convert` rerun" for consistency, but nothing requires it.
- `agents/babysitter.md:37` ("head branch may be checked out in a task worktree, so work detached") has no meaning in the clone model. The scratch is from `origin/<head>`, so the rationale should be dropped rather than renamed. Item 9 covers "worktree wording follows".
- The ticket reads against a `checkout.sh` that is not merged yet. The criterion "header wins over design" handles any drift.
