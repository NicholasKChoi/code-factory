---
description: Bring this repo's code-factory state up to the installed plugin version - run each pending migration (state dir layout, new REPO.md fields, format changes), then commit the state.
---

# code-factory: upgrade

Updating the plugin (`/plugin update`, or `git pull` in a local clone) changes the engine. This
command brings one repo's state dir up to it. Run it from the code repo's main checkout or any
worktree, in an interactive session: migrations may ask the owner, and one may need a normal shell.
With `REPO.md` `upgrade.auto` true, a manager pass that holds its project's lock runs steps 2 and 3
itself for the migrations that can run unattended (manage.md Load state), so this command then finds
nothing pending. It is left to the owner when `upgrade.auto` is false or missing, when another
project's manager on this repo holds its lock, and from the first migration that stops the
auto-upgrade (`unattended: no`, an exit 3 with `normal-shell:`, or another failure); a drive pass
files a handoff item for it (manage.md Mode: `drive`, Handoffs).

## 1. Check

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/locate.sh"
```

`FACTORY_DIR` is the path it prints. Then, each as its own call with the path written in:

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/state-version.sh" "$FACTORY_DIR"
bash "${CLAUDE_PLUGIN_ROOT}/scripts/lock.sh" status
```

- Exit 2 (no `REPO.md`): point the user at `/code-factory:init` and stop.
- Exit 0: say the state is current (`stateVersion` n), do the permissions check below, and stop.

**Permissions check** (every run, also when the state is current): look up each rule independently
across `<code repo>/.claude/settings.local.json` and `~/.claude/settings.json`; a rule counts only when it is the
current rule: the exact `permissions.allow` entry `allow.sh` would write for the script now, with the
current `${CLAUDE_PLUGIN_ROOT}` resolved. An entry for the same script name under another path (an older
install or plugin location) is reported missing. Always look up
`next.sh`, `pull-main.sh`, `fold-knowledge.sh`, `discovery.sh`, `decided.sh`, `simplify-proof.sh`, `batch-risk.sh`, `pass-context.sh`, `code-repo.sh`, `babysit-start.sh`, `drive-cost.py`, `verdict.py`, `run-pass.py`, `retro-gather.sh`, `driver-handoff.py`, `question-bot.sh start` (the current rule is
the `start` entry; an entry for `question-bot.sh stop` or any other form does not count, since
only `start` is allowed), `stale-body.sh`, `pr.sh`, `push.sh`, and `rebase.sh`. When `REPO.md` `autoMerge.maxMergeRisk` is set, also look up
rules for `merge.sh`, `checks-evidence.sh`, and `merge-message.sh`; when `maxMergeRisk` is empty but `babysit` is
true, look up `checks-evidence.sh` alone (babysit's drive-pass CI wait calls it); with `maxMergeRisk` empty and
`babysit` false those three lookups are skipped. The other lookups always run. Name every rule listed in neither file, by script, then print one
command for all of them, for the owner to run in a normal shell or with `! `:
`bash "${CLAUDE_PLUGIN_ROOT}/scripts/allow.sh" [--with-prs] [--with-merge] [--user] "$(git rev-parse --show-toplevel)"`
The flags are the union of what the missing rules need, each at most once: none for `next.sh`,
`pull-main.sh`, `fold-knowledge.sh`, `discovery.sh`, `decided.sh`, `simplify-proof.sh`, `batch-risk.sh`, `pass-context.sh`, `code-repo.sh`, `babysit-start.sh`, `drive-cost.py`, `verdict.py`, `run-pass.py`, `retro-gather.sh`, `driver-handoff.py`, `question-bot.sh start`, `stale-body.sh`, `checks-evidence.sh`, or `merge-message.sh` (`allow.sh`
grants these without a flag); `--with-prs` when `push.sh`, `pr.sh`, or `rebase.sh` is missing; `--with-prs --with-merge` when
the `merge.sh` rule is missing. So a gap of only `checks-evidence.sh` or `merge-message.sh` prints plain `allow.sh`.
`[--user]` stays as shown (init.md Permissions explains the scope and flags and recommends
`--with-prs`). `push.sh` is the broad rule: it passes any argument to `git push`, so it can force-push
or delete a branch; `rebase.sh` force-pushes the open PRs of a stack and a standalone PR that fell behind the base; the owner can decline both by omitting `--with-prs`. The `checks-evidence.sh` lookup
fires whatever `requireChecks` is, since `allow.sh` is idempotent and re-running it is harmless.
What each missing rule costs: without the `merge.sh` rule every auto-merge in a drive pass is denied;
without the `checks-evidence.sh` rule the auto-merge's checks-evidence call and babysit's drive-pass CI wait are denied; without the
`merge-message.sh` rule the auto-merge's preparation call is denied; without the
`next.sh`, `fold-knowledge.sh`, `discovery.sh`, or `question-bot.sh start` rule the drive pass's call
to that script is denied; without the `decided.sh` rule the research agent's call is denied and its board items carry no `Decided so far` lines; without the `simplify-proof.sh` rule the batch gate's proof-check call
is denied; without the `batch-risk.sh` rule the batch gate's risk call is denied and the gate treats
every member as `high` (manage.md Batch gate); without the `push.sh` rule the push of a task branch is denied; without the `pr.sh` rule
tech-lead cannot open a PR or set its body; without the `rebase.sh` rule the manager's stack rebase and its rebase of a standalone PR behind the base are denied; without the `stale-body.sh` rule every stale-body check is denied; without the `pull-main.sh` rule the reconcile's
pull call is denied; without the `pass-context.sh` rule every context-cap check in a drive pass is denied,
so the pass logs an `issue:` and runs past the cap; without the `code-repo.sh` rule the nested call in the
`ticket-lint.py --spec` lint of spec-gate, the ticket agent, and manage.md's low-risk spec check is denied in a
drive pass; without the `verdict.py` rule every gate agent's verdict check is denied in a drive pass;
without the `babysit-start.sh` rule the babysitting start after an update push or FIXED push that
rebased PRs above it, and after a `direct` Rebases run, is denied, so nothing starts there;
without the `drive-cost.py` rule an interactive retro's cost call stops for the owner's approval;
without the `run-pass.py` rule an interactive call of the pass driver stops for the owner's approval;
without the `retro-gather.sh` rule the retro agent's `gather` call and the retro pipeline's `record`
call each stop for the owner's approval;
without the `ticket-deps.py` rule the standalone and docs ticket stage's dependency call is denied in a drive pass, so a new ticket gets no `Depends on` from files other open tasks touch;
without the `driver-handoff.py` rule the manager's Driver handoff calls are denied in a drive pass, so
the handoff file stays and every later driver pass falls back to a session.
- A live manager lock whose `repo` is this repo: name its project, mode, and phase, and stop; a
  migration under a running manager can lose its writes. Go on only when the owner says it is gone.

## 2. Migrate

Run the pending migrations in the printed order, one at a time:

- `.sh`: `bash <file> "$FACTORY_DIR"`. Show its output. Exit 3 with a `normal-shell:` line means
  the sandbox blocks it: stop, show the printed command for the owner to run once from a shell
  outside Claude Code (a `!` command runs in the same sandbox), and say to run
  `/code-factory:upgrade` again afterwards, which goes on from the next migration. Any other nonzero
  exit stops the upgrade: report the migration, the error, and the version reached.
- `.md`: follow its instructions on the state dir. They are idempotent: skip any part already done.

After each one succeeds, set `stateVersion` in `$FACTORY_DIR/REPO.md` to its number (add the line
after `stateBranch` when missing), so a failure later resumes from there.

Collect every `cleanup:` line a migration prints: commands the sandbox cannot run.

## 3. Commit

```bash
git -C "$FACTORY_DIR" status --short
git -C "$FACTORY_DIR" add -A && git -C "$FACTORY_DIR" commit -m "code-factory: upgrade state to v<n>"
```

Push when `REPO.md` `pushState` is true. Report the version reached, one line per migration applied,
and the cleanup commands for the user to run from a shell outside Claude Code.

## Writing a migration

For maintainers of the plugin. Each change that existing state must follow (a `REPO.md` field added,
renamed, or reshaped; a file format change; a state dir layout change) ships with one file in
`migrations/`, numbered one above the last: `NNN-<slug>.sh` taking the state dir as `$1`, or
`NNN-<slug>.md` with instructions for this command. Within its first five lines it says
`required: yes` when the manager cannot work correctly without it, else `required: no`. Next to it,
also within the first five lines, it says `unattended: yes` when it can run with no owner present (it
asks the owner nothing and needs no normal shell beyond its own `normal-shell:` exit 3), else
`unattended: no`; a manager pass's auto-upgrade stops before an `unattended: no` migration
(`${CLAUDE_PLUGIN_ROOT}/scripts/upgrade-plan.sh` applies this rule). A missing
`unattended:` line means safe to run unattended, so a `.sh` step that needs a normal shell stops
itself with exit 3 and a `normal-shell:` line. It must be
idempotent, and must keep every value the owner set. Bump `stateVersion` in `templates/REPO.md` to
the new number in the same commit.
